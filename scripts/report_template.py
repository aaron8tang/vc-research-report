# -*- coding: utf-8 -*-
"""
VC/PE 行业深度投资研究报告 - PDF 模板引擎
================================================
本脚本提供专业级投资研究报告PDF的通用样式、组件和工具函数。
使用方式：复制本文件，修改封面和章节内容，即可生成任意赛道的报告。

依赖：pip install reportlab
字体：自动检测 Windows/macOS/Linux 系统中文字体
"""

import os
import datetime
from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import mm
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle,
    PageBreak, HRFlowable
)
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.enums import TA_LEFT, TA_CENTER, TA_RIGHT, TA_JUSTIFY
from reportlab.platypus import Flowable


# ═══════════════════════════════════════════════════════════════════════════════
# 一、字体注册（跨平台自动检测）
# ═══════════════════════════════════════════════════════════════════════════════

def register_fonts():
    """注册系统中可用的中文字体，按优先级尝试 Windows/macOS/Linux"""
    candidates = [
        # Windows - TTC文件需要指定子字体索引
        ("MSYH",   r"C:\Windows\Fonts\msyh.ttc", 0),  # 微软雅黑 Regular
        ("MSYHBD", r"C:\Windows\Fonts\msyh.ttc", 1),  # 微软雅黑 Bold
        ("SimHei", r"C:\Windows\Fonts\simhei.ttf", None),
        ("SimSun", r"C:\Windows\Fonts\simsun.ttc", 0),
        # macOS
        ("PingFang", "/System/Library/Fonts/PingFang.ttc", 0),
        ("STHeiti",  "/System/Library/Fonts/STHeiti Light.ttc", None),
        # Linux (Ubuntu/Debian)
        ("NotoSans", "/usr/share/fonts/truetype/noto/NotoSansCJK-Regular.ttc", None),
        ("WenQuanYi", "/usr/share/fonts/truetype/wqy/wqy-microhei.ttc", None),
    ]
    registered = []
    for item in candidates:
        name, path = item[0], item[1]
        subfont_idx = item[2] if len(item) > 2 else None
        
        if os.path.exists(path):
            try:
                if subfont_idx is not None:
                    pdfmetrics.registerFont(TTFont(name, path, subfontIndex=subfont_idx))
                else:
                    pdfmetrics.registerFont(TTFont(name, path))
                registered.append(name)
                print(f"[Font] ✓ 注册成功: {name} <- {path}" + (f" (subfont={subfont_idx})" if subfont_idx else ""))
            except Exception as e:
                print(f"[Font] ✗ 注册失败 {name}: {e}")
    
    if not registered:
        print("[Font] ⚠️  警告: 没有成功注册任何中文字体，中文可能显示为乱码")
    return registered


register_fonts()


def get_cn_font():
    """获取第一个可用的中文字体名"""
    for name in ["MSYH", "PingFang", "NotoSans", "SimHei", "STHeiti", "SimSun", "WenQuanYi"]:
        try:
            pdfmetrics.getFont(name)
            return name
        except Exception:
            pass
    return "Helvetica"


CN = get_cn_font()


# ═══════════════════════════════════════════════════════════════════════════════
# 二、配色方案（深蓝主题，对标一线投研机构风格）
# ═══════════════════════════════════════════════════════════════════════════════

C_DARK   = colors.HexColor("#0D2B5E")   # 主标题、强调文字
C_MID    = colors.HexColor("#1A56A4")   # 二级标题、表头、分隔线
C_LIGHT  = colors.HexColor("#EBF2FF")   # 信息框背景、KPI指标背景
C_GOLD   = colors.HexColor("#D4A017")   # 金色强调（可选）
C_RED    = colors.HexColor("#C0392B")   # 风险/下降指标
C_GREEN  = colors.HexColor("#1A8C4E")   # 正面/增长指标
C_GDARK  = colors.HexColor("#2C3E50")   # 正文主色
C_GMID   = colors.HexColor("#7F8C8D")   # 辅助文字、来源标注
C_GLIGHT = colors.HexColor("#F5F5F5")   # 分隔线（浅色）
C_THDAL  = colors.HexColor("#F0F4FF")   # 表格交替行背景
C_WHITE  = colors.white


# ═══════════════════════════════════════════════════════════════════════════════
# 三、段落样式定义
# ═══════════════════════════════════════════════════════════════════════════════

def S(name, **kw):
    """快速创建段落样式（自动填充默认值）"""
    defaults = dict(fontName=CN, leading=18, textColor=C_GDARK)
    defaults.update(kw)
    return ParagraphStyle(name, **defaults)


# 一级标题（章）
H1 = S("h1", fontSize=16, leading=26, textColor=C_DARK, spaceBefore=16, spaceAfter=8)
# 二级标题（节）
H2 = S("h2", fontSize=13, leading=22, textColor=C_MID, spaceBefore=12, spaceAfter=6)
# 三级标题
H3 = S("h3", fontSize=11, leading=18, textColor=C_DARK, spaceBefore=8, spaceAfter=4)
# 正文段落（两端对齐）
BD = S("bd", fontSize=10, leading=17, alignment=TA_JUSTIFY, spaceBefore=2, spaceAfter=2)
# 列表项（带缩进）
BL = S("bl", fontSize=10, leading=17, leftIndent=14, spaceBefore=2, spaceAfter=2)
# 图表标题/数据来源（居中、灰色）
CA = S("ca", fontSize=9, leading=13, textColor=C_GMID, alignment=TA_CENTER, spaceBefore=3, spaceAfter=6)
# 页脚
FT = S("ft", fontSize=8, leading=12, textColor=C_GMID, alignment=TA_CENTER)
# 免责声明
DS = S("ds", fontSize=8.5, leading=14, textColor=C_GMID, alignment=TA_JUSTIFY, spaceBefore=3, spaceAfter=3)
# 目录一级项
TC = S("tc", fontSize=11, leading=22)
# 目录二级项
TS = S("ts", fontSize=10, leading=20, textColor=C_GMID, leftIndent=20)


# ═══════════════════════════════════════════════════════════════════════════════
# 四、组件库
# ═══════════════════════════════════════════════════════════════════════════════

class SDiv(Flowable):
    """章节分隔线（深蓝色横条）"""
    def __init__(self, w=155*mm, h=3, c=C_MID):
        super().__init__()
        self.w = w
        self.height = h
        self.c = c

    def draw(self):
        self.canv.setFillColor(self.c)
        self.canv.rect(0, 0, self.w, self.height, stroke=0, fill=1)


def tbl(data, cw=None, hbg=C_MID):
    """
    数据表格组件

    参数:
        data: 二维列表，第一行为表头
        cw: 列宽列表（单位mm），如 [30*mm, 50*mm, 75*mm]
        hbg: 表头背景色（默认深蓝）

    返回: Table 对象，可直接 append 到 story
    """
    t = Table(data, colWidths=cw, repeatRows=1)
    n = len(data)
    sty = [
        ("BACKGROUND", (0, 0), (-1, 0), hbg),
        ("TEXTCOLOR",  (0, 0), (-1, 0), C_WHITE),
        ("FONTNAME",   (0,0), (-1,-1), CN),
        ("FONTSIZE",   (0,0), (-1,0), 9),
        ("FONTSIZE",   (0,1), (-1,-1), 9),
        ("ALIGN",      (0, 0), (-1, 0), "CENTER"),
        ("VALIGN",     (0, 0), (-1, -1), "MIDDLE"),
        ("TOPPADDING",    (0, 0), (-1, -1), 5),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
        ("LEFTPADDING",   (0, 0), (-1, -1), 5),
        ("RIGHTPADDING",  (0, 0), (-1, -1), 5),
        ("GRID",      (0, 0), (-1, -1), 0.4, colors.HexColor("#D0D8E8")),
        ("LINEBELOW", (0, 0), (-1, 0), 1.5, C_MID),
    ]
    # 交替行背景色
    for i in range(1, n):
        if i % 2 == 0:
            sty.append(("BACKGROUND", (0, i), (-1, i), C_THDAL))
    t.setStyle(TableStyle(sty))
    return t


def infobox(title, lines, bg=C_LIGHT, bc=C_MID):
    """
    信息高亮框组件

    参数:
        title: 标题文字
        lines: 要点列表（字符串列表）
        bg: 背景色（默认浅蓝）
        bc: 边框色（默认深蓝）

    返回: Table 对象
    """
    inner = [Paragraph("<b>" + title + "</b>", H3)]
    for ln in lines:
        inner.append(Paragraph("* " + ln, BL))
    t = Table([[inner]], colWidths=[155*mm])
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), bg),
        ("LINEABOVE",  (0, 0), (-1, 0), 2, bc),
        ("TOPPADDING",    (0, 0), (-1, -1), 10),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 10),
        ("LEFTPADDING",   (0, 0), (-1, -1), 12),
        ("RIGHTPADDING",  (0, 0), (-1, -1), 12),
    ]))
    return t


# ═══════════════════════════════════════════════════════════════════════════════
# 五、页眉页脚
# ═══════════════════════════════════════════════════════════════════════════════

REPORT_TITLE = "行业深度投资研究报告"   # ← 修改为实际赛道名称
REPORT_ORG = "机密 | 仅供内部使用"      # ← 修改为实际机构名称

def on_page(canvas, doc):
    """每页自动添加页眉页脚"""
    canvas.saveState()
    w, h = A4

    # 页眉
    canvas.setFont(CN, 8)
    canvas.setFillColor(C_GMID)
    canvas.drawString(20*mm, h - 12*mm, REPORT_TITLE)
    canvas.drawRightString(w - 20*mm, h - 12*mm, REPORT_ORG)
    canvas.setStrokeColor(C_GLIGHT)
    canvas.setLineWidth(0.5)
    canvas.line(20*mm, h - 14*mm, w - 20*mm, h - 14*mm)

    # 页脚
    canvas.setFont(CN, 8)
    canvas.setFillColor(C_GMID)
    canvas.drawString(20*mm, 10*mm, "免责声明：本报告仅供参考，不构成投资建议")
    canvas.drawRightString(w - 20*mm, 10*mm, f"第 {doc.page} 页")
    canvas.line(20*mm, 13*mm, w - 20*mm, 13*mm)

    canvas.restoreState()


# ═══════════════════════════════════════════════════════════════════════════════
# 六、封面模板
# ═══════════════════════════════════════════════════════════════════════════════

def make_cover(story, sector_name_cn, sector_name_en, report_date,
               kpi_cards, meta_info):
    """
    生成报告封面

    参数:
        sector_name_cn: 赛道中文名称（如"具身智能与世界模型赛道"）
        sector_name_en: 赛道英文名称（如"Embodied Intelligence & World Model"）
        report_date: 报告日期（如"2026年4月21日"）
        kpi_cards: KPI指标卡片，格式为 [[值列表], [标签列表]]，最多4个
                   例如: [["万亿+", "200亿+"], ["2035市场预测", "2026Q1融资"]]
        meta_info: 元数据列表，格式为 [[键, 值], ...]
                   例如: [["研究对象", "具身智能"], ["数据来源", "NeoData"]]
    """
    story.append(Spacer(1, 28*mm))

    # 顶部标签条
    tag = Table([[f"行业深度研究报告   |   {report_date}"]], colWidths=[155*mm])
    tag.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), C_MID),
        ("TEXTCOLOR",  (0, 0), (-1, -1), C_WHITE),
        ("FONTNAME",   (0, 0), (-1, -1), CN),
        ("FONTSIZE",   (0, 0), (-1, -1), 10),
        ("ALIGN",      (0, 0), (-1, -1), "CENTER"),
        ("TOPPADDING",    (0, 0), (-1, -1), 8),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 8),
    ]))
    story.append(tag)
    story.append(Spacer(1, 14*mm))

    # 标题
    ct1 = ParagraphStyle("ct1", fontName=CN, fontSize=28, leading=40,
                         textColor=C_DARK, alignment=TA_CENTER)
    ct2 = ParagraphStyle("ct2", fontName=CN, fontSize=20, leading=30,
                         textColor=C_MID, alignment=TA_CENTER)
    ct3 = ParagraphStyle("ct3", fontName="Helvetica", fontSize=12, leading=18,
                         textColor=C_GMID, alignment=TA_CENTER)

    story.append(Paragraph(sector_name_cn, ct1))
    story.append(Paragraph("行业深度投资研究报告", ct2))
    story.append(Spacer(1, 6*mm))
    story.append(HRFlowable(width="100%", thickness=2, color=C_MID))
    story.append(Spacer(1, 4*mm))
    if sector_name_en:
        story.append(Paragraph(sector_name_en, ct3))
    story.append(Spacer(1, 12*mm))

    # KPI 指标卡片
    if kpi_cards and len(kpi_cards) >= 2:
        n_cols = len(kpi_cards[0])
        kpi = Table(kpi_cards, colWidths=[155*mm / n_cols] * n_cols)
        kpi.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), C_LIGHT),
            ("TEXTCOLOR",  (0, 0), (-1, 0), C_DARK),
            ("FONTNAME",   (0,0), (-1,-1), CN),
            ("FONTSIZE",   (0,0), (-1,0), 18),
            ("FONTSIZE",   (0,1), (-1,1), 8),
            ("TEXTCOLOR",  (0, 1), (-1, 1), C_GMID),
            ("ALIGN",      (0, 0), (-1, -1), "CENTER"),
            ("TOPPADDING",    (0, 0), (-1, -1), 10),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 8),
            ("GRID",      (0, 0), (-1, -1), 0.5, colors.HexColor("#D0D8E8")),
            ("LINEABOVE", (0, 0), (-1, 0), 2, C_MID),
        ]))
        story.append(kpi)
        story.append(Spacer(1, 10*mm))

    # 分隔线
    story.append(HRFlowable(width="100%", thickness=1, color=C_GLIGHT))
    story.append(Spacer(1, 5*mm))

    # 元数据
    if meta_info:
        meta = Table(meta_info, colWidths=[35*mm, 120*mm])
        meta.setStyle(TableStyle([
            ("FONTNAME",    (0, 0), (-1, -1), CN),
            ("FONTSIZE",    (0, 0), (-1, -1), 9),
            ("TEXTCOLOR",   (0, 0), (0, -1), C_MID),
            ("TEXTCOLOR",   (1, 0), (1, -1), C_GDARK),
            ("TOPPADDING",    (0, 0), (-1, -1), 5),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
            ("LEFTPADDING",   (0, 0), (-1, -1), 5),
            ("LINEBELOW",  (0, 0), (-1, -2), 0.3, colors.HexColor("#E0E8F5")),
        ]))
        story.append(meta)
    story.append(PageBreak())


# ═══════════════════════════════════════════════════════════════════════════════
# 七、目录模板
# ═══════════════════════════════════════════════════════════════════════════════

def make_toc(story, chapters):
    """
    生成报告目录

    参数:
        chapters: 章节列表，格式为 [(标题, 是否子节), ...]
                  例如: [("一、行业概览", False), ("1.1 赛道定义", True)]
    """
    story.append(Paragraph("目  录", H1))
    story.append(SDiv())
    story.append(Spacer(1, 5*mm))
    for text, is_sub in chapters:
        story.append(Paragraph(text, TS if is_sub else TC))
    story.append(PageBreak())


# ═══════════════════════════════════════════════════════════════════════════════
# 八、免责声明
# ═══════════════════════════════════════════════════════════════════════════════

def make_disclaimer(story, org_name="本机构"):
    """生成免责声明页"""
    story.append(Spacer(1, 20*mm))
    story.append(Paragraph("免责声明", H1))
    story.append(SDiv())
    story.append(Spacer(1, 5*mm))

    disclaimer_items = [
        f"{org_name}（以下简称'本机构'）对本报告的信息来源、数据的准确性及完整性不作任何保证。",
        "本报告所载信息、意见和推测仅反映本机构于发布本报告当日的判断，该等信息、意见和推测可能随时变更。",
        "本报告中的信息或所表述的意见并不构成对任何人的投资建议，在任何情况下，本机构不对任何人因使用本报告中的任何内容所引致的任何损失负任何责任。",
        "本报告的版权归本机构所有，未经本机构事先书面许可，任何机构或个人不得以任何形式复制、翻版、刊登、转载和引用，否则由此造成的一切不良后果及法律责任由私自引用者承担。",
        "本报告中的市场规模、融资数据、企业估值等信息来源于公开渠道和第三方数据平台，本机构未对上述数据的独立性和准确性进行审慎核查。",
        "本报告提及的上市公司标的仅为行业分析参考，不构成任何形式的买入、卖出或持有建议。",
    ]
    for item in disclaimer_items:
        story.append(Paragraph("* " + item, DS))


# ═══════════════════════════════════════════════════════════════════════════════
# 九、PDF 文件生成
# ═══════════════════════════════════════════════════════════════════════════════

def generate_pdf(story, output_path, report_title=None):
    """
    生成最终 PDF 文件

    参数:
        story: 已填充所有内容的 Flowable 列表
        output_path: 输出 PDF 文件路径
        report_title: 页眉标题（如不指定则使用全局 REPORT_TITLE）
    """
    doc = SimpleDocTemplate(
        output_path,
        pagesize=A4,
        leftMargin=20*mm,
        rightMargin=20*mm,
        topMargin=18*mm,
        bottomMargin=18*mm,
        title=report_title or REPORT_TITLE,
    )
    doc.build(story, onFirstPage=on_page, onLaterPages=on_page)
    return output_path


# ═══════════════════════════════════════════════════════════════════════════════
# 十、使用示例（直接运行时生成一个空白模板）
# ═══════════════════════════════════════════════════════════════════════════════

if __name__ == "__main__":
    story = []

    # 1. 封面
    make_cover(story,
        sector_name_cn="[赛道名称]赛道",
        sector_name_en="[English Sector Name]",
        report_date=datetime.date.today().strftime("%Y年%m月%d日"),
        kpi_cards=[
            ["KPI 1", "KPI 2", "KPI 3", "KPI 4"],
            ["标签1",   "标签2",   "标签3",   "标签4"],
        ],
        meta_info=[
            ["研究对象", "[赛道名称]"],
            ["研究时点", datetime.date.today().strftime("%Y年%m月%d日")],
            ["数据来源", "NeoData金融数据服务、公开研究报告、公开市场信息"],
            ["报告级别", "PE/VC 一级市场投决参考 | 机密，仅供内部使用"],
        ]
    )

    # 2. 目录
    make_toc(story, [
        ("一、行业概览", False),
        ("1.1  赛道定义与分层", True),
        ("1.2  核心驱动力", True),
        ("1.3  政策时间线", True),
        ("二、市场规模", False),
        ("2.1  国内市场预测", True),
        ("2.2  全球市场预测", True),
        ("2.3  细分市场拆解", True),
        ("三、竞争格局", False),
        ("3.1  全球竞争态势", True),
        ("3.2  国内头部企业", True),
        ("3.3  产业链图谱", True),
        ("四、技术路径", False),
        ("4.1  核心技术演进", True),
        ("4.2  数据飞轮与训练瓶颈", True),
        ("4.3  技术成熟度判断", True),
        ("五、投资逻辑", False),
        ("5.1  PE/VC 投资框架", True),
        ("5.2  分层投资策略", True),
        ("5.3  政府引导基金逻辑", True),
        ("六、风险因素", False),
        ("6.1  技术与商业化风险", True),
        ("6.2  政策与供应链风险", True),
        ("七、标的推荐", False),
        ("7.1  一级市场标的", True),
        ("7.2  二级市场标的", True),
        ("7.3  综合评分矩阵", True),
    ])

    # 3. 各章节内容（在此添加 ch1() ~ ch7() 调用）
    story.append(Paragraph("[各章节内容在此填充]", BD))
    story.append(PageBreak())

    # 4. 免责声明
    make_disclaimer(story)

    # 5. 生成 PDF
    out = generate_pdf(story, "投资研究报告_模板.pdf")
    print(f"模板PDF已生成：{out}")
