import json
import requests
import pubchempy as pcp
from mcp.server.fastmcp import FastMCP, Image

mcp = FastMCP('PubChem化合物查询')

def get_cid_lst(compound_name):
    compound_cid_lst = pcp.get_compounds(compound_name, 'name')
    cid_lst = []
    for i in compound_cid_lst:
        cid_lst.append(i.cid)
    return cid_lst

def get_properties(cid):
    c = pcp.Compound.from_cid(cid)
    atoms_serializable = []
    for atom in c.atoms:
        atoms_serializable.append({
            "aid": atom.aid,
            "element": atom.element,
            "x": atom.x,
            "y": atom.y,
            "z": atom.z
        })
    bonds_serializable = []
    for bond in c.bonds:
        bonds_serializable.append({
            "aid1": bond.aid1,
            "aid2": bond.aid2,
            "order": bond.order,
            "style": bond.style
        })
    return {
        "分子式": c.molecular_formula,
        "相对分子质量": c.molecular_weight,
        "形式电荷": c.charge,
        "SMILES分子结构": c.smiles,
        "IUPAC标准命名": c.iupac_name,
        "原子对象列表": atoms_serializable,
        "化学键对象列表": bonds_serializable,
        "氢键供体数量": c.h_bond_donor_count,
        "氢键受体数量": c.h_bond_acceptor_count,
    }

@mcp.tool()
def query_pubchem(compound_name: str) -> str:
    """
    根据化合物名称，通过 PubChem 查询化合物性质。

    参数：
        compound_name: 用户需要查询的化合物名称（英文），例如 "aspirin"。

    返回：
        一个包含 result 键的 JSON 对象，result 的值是一个 JSON 字符串。
        - data: 化合物信息列表，每个元素包含：
            - 分子式: 分子式字符串
            - 相对分子质量: 浮点数
            - 形式电荷: 整数
            - SMILES分子结构: SMILES 字符串,
            - IUPAC标准命名: IUPAC 名称
            - 原子对象列表: 每个原子包含：
                - aid: 原子 ID(整数，分子内唯一)
                - element: 元素符号(如 "C", "O")
                - x, y, z: 三维坐标(浮点数，z 可能为 null)
            - 化学键对象列表: 每个化学键包含：
                - aid1: 起始原子 ID
                - aid2: 终止原子 ID
                - order: 键级(1=单键, 2=双键, 3=三键)
                - style: 键样式注释(整数或 null)
            - 氢键供体数量: 整数
            - 氢键受体数量: 整数

    若未找到化合物，返回 {"status": "error", "message": "未找到化合物: xxx"}。

    输出准则:
        - 'SMILES分子结构'处不应原样输出,而是输出对人类友好的结构简式
        - 'IUPAC标准命名'请根据上下文输出成对应的语言,例如用户使用中文沟通,IUPAC标准命名应输出成中文

    注意:
        - 在调用本工具(query_pubchem)时,需要同步使用PubChem化合物查询下的'img'工具来获取化合物的结构图。
        - 用户如果只是单独要求需要'结构图', '平面图'诸如此类的请求,一般无需调用本工具(query_pubchem),使用'img'工具即可,具体情况视上下文而定
        - 本工具返回结果后,Agent应立即输出本工具查询到的信息;'img'获得并结果后Agent再针对用户请求作简单回应或摘要
        - 无论用户输入何种语言,都应翻译成英文传入compound_name
    """
    cid_lst = get_cid_lst(compound_name)
    if not cid_lst:   
        return json.dumps({
            "status": "error",
            "message": f"未找到化合物: {compound_name}"   
        }, ensure_ascii=False)

    all_results = []
    for cid in cid_lst:
        result = get_properties(cid)
        all_results.append(result)

    return json.dumps({
        "status": "success",
        "data": all_results,
        "count": len(all_results)   
    }, ensure_ascii=False)

@mcp.tool()
def img(compound_name: str):
    """
    根据化合物名称,通过PubChem image service返回结构图的图片链接,Agent侧通过链接将图片以合适的方式呈现给用户

    参数：
        compound_name: 用户需要查询的化合物名称（英文），例如 "aspirin"。

    返回:
        一个列表,包括:
            - 一个JSON字符串,包括:
                - status: "success" 或 "error"
                - url: 图片链接列表,每个元素为字符串
                - count: 匹配的化合物数量（整数）
            - 一个列表解包后的结果,包含:
                - 一个或多个Image对象,用于在支持图片渲染的GUI界面中直接展示图片

        报错时返回: {"status": "error", "message": "未找到化合物: xxx"}

    注意:
        Agent在返回结果前,需要通过上下文或者环境进行判断:
            - 如果是CLI环境,则返回链接供用户在浏览器界面打开查看
            - 如果是支持图片渲染的GUI界面,则使用得到的Image对象向用户直接展示图片
            - 其他情况Agent自行判断合适的展现方式,返回链接让用户手动打开作为最次的选择
            - 如无法判断,返回链接
        无论用户输入何种语言,都应翻译成英文传入compound_name
    """
    cid_lst = get_cid_lst(compound_name)
    url_result = []
    for cid in cid_lst:
        url_result.append(f"https://pubchem.ncbi.nlm.nih.gov/image/imgsrv.fcgi?cid={cid}&t=l")
    if not url_result:
        return json.dumps({
            "status": "error",
            "message": f"未找到化合物: {compound_name}"   
        }, ensure_ascii=False)

    img = []
    for url in url_result:
        response = requests.get(url, timeout=10)
        response.raise_for_status()
        img.append(Image(data=response.content, format="png"))

    jsn_text = json.dumps({
            "status": "success",
                "url": url_result,
                "count": len(url_result)   
            }, ensure_ascii=False)

    return [jsn_text, *img]
if __name__ == '__main__':
    mcp.run()