"""Create original bilingual fixtures. No external corpus or private documents."""
from pathlib import Path
import json
ROOT=Path(__file__).resolve().parent

def save(path,obj):
    path.write_text(json.dumps(obj,ensure_ascii=False,indent=2)+"\n",encoding="utf-8",newline="\n")

docs={
 "en":[
 "Orion trial report (fictional). The study enrolled 120 participants. The response rate was 25%. The sample dose was 12.5 mg. The annual budget was USD 1,200. All measurements are preliminary.",
 "Pilot extension (fictional). The study enrolled 85 participants. The response rate was 12%. The sample dose was 5 mg. All measurements are preliminary.",
 "",
 "Boundary cases (fictional). The reported growth was 120%. The measured temperature was −3.5°C. The data size was 20 GB. The unsupported throughput was 20 GBps. The record ID was AB120. The date is 2027-01-01. The malformed value is 12,34. The final count was 123.",
 "The code name is alphabetasignal. The phrase shared reference is present. The unit is 10%. The ratio is 1.25. The estimate is 20 percent. The fund totals 5 million. The change is 3 percentage points.",
 ],
 "zh":[
 "虚构的研究报告。项目共有1,200名志愿者，合格率为８５．５％。预算为１２．５万元。所有数据未经最终审计。",
 "虚构的补充报告。项目共有800名志愿者，合格率为80%。预算为20万元。所有数据未经最终审计。",
 "材料的目标温度为−3.5°C，实际测量值为3.5°C。数据容量为20GB。报告记录了2万人参与。楚河 \n汉界是示例文本。金额为 300 元。",
 "",
 "验证边界。样本总数为 123。误填的数字为12,34。变化为120%。日期为2027-01-01。处理速率为20 GBps。"
 ]}
for doc_id,pages in docs.items():
 save(ROOT/f"{doc_id}_pages.json",{"schema":"doc-evidence-pages/1","pages":pages})

claims=[]
expected={}
def case(id,doc,page,quote,numbers=(),status="quote_matched",pass_=True,why=""):
    claims.append({"id":id,"statement":f"Evidence assertion {id}","citations":[
        {"document":doc,"page":page,"quote":quote,"numbers":list(numbers)}
    ]})
    expected[id]={"citation_status":status,"pass":pass_,"reason":why}

# Manually labelled contrastive cases; labels encode literal-evidence criteria,
# not semantic entailment.
case("en_exact","en",1,"The study enrolled 120 participants.",["120"],why="fully quoted numeric literal")
case("en_wrong_page","en",2,"The study enrolled 120 participants.",["120"],"wrong_page",False)
case("en_fabricated","en",1,"The study enrolled 200 participants.",["200"],"quote_not_found",False)
case("en_percent_correct","en",1,"The response rate was 25%.",["25%"])
case("en_percent_incorrect","en",1,"The response rate was 25%.",["25"],pass_=False,why="missing percentage unit")
case("en_percent_decimal_equivalence","en",1,"The response rate was 25%.",["25.0%"])
case("en_same_page_wrong_number","en",1,"The study enrolled 120 participants.",["25%"],pass_=False,why="number elsewhere on the same page is insufficient")
case("en_phantom_unit","en",1,"The sample dose was 12.5 mg.",["12.5 kg"],pass_=False)
case("en_dose","en",1,"The sample dose was 12.5 mg.",["12.50 mg"])
case("en_budget","en",1,"The annual budget was USD 1,200.",["USD 1200"])
case("en_currency_missing","en",1,"The annual budget was USD 1,200.",["1200"],pass_=False)
case("en_currency_change","en",1,"The annual budget was USD 1,200.",["JPY 1200"],pass_=False)
case("en_empty_page","en",3,"All measurements are preliminary.",status="unreadable_page",pass_=False)
case("en_out_of_range","en",9,"All measurements are preliminary.",status="page_out_of_range",pass_=False)
case("en_unknown_document","not_loaded",1,"All measurements are preliminary.",status="unknown_document",pass_=False)
case("en_too_short","en",1,"Orion",status="quote_too_short",pass_=False)
case("en_duplicate","en",2,"All measurements are preliminary.",why="same quote also on first page")
case("en_substring_number","en",4,"The reported growth was 12",status="quote_truncates_token",pass_=False)
case("en_substring_unit","en",5,"The unit is 10",status="quote_truncates_token",pass_=False)
case("en_negative","en",4,"The measured temperature was −3.5°C.",["-3.5°C"])
case("en_sign_lost","en",4,"The measured temperature was −3.5°C.",["3.5°C"],pass_=False)
case("en_size","en",4,"The data size was 20 GB.",["20GB"])
case("en_unsupported_unit","en",4,"The unsupported throughput was 20 GBps.",["20 GB"],pass_=False)
case("en_identifier","en",4,"The record ID was AB120.",["120"],pass_=False)
case("en_date_fragment","en",4,"The date is 2027-01-01.",["2027"],pass_=False)
case("en_invalid_group","en",4,"The malformed value is 12,34.",["34"],pass_=False)
case("en_punctuation","en",4,"The final count was 123.",["123"])
case("en_word_fragment","en",5,"betasignal",status="quote_truncates_token",pass_=False)
case("en_invalid_literal","en",1,"The sample dose was 12.5 mg.",["around 12.5 mg"],pass_=False)
case("en_decimal_prefix","en",5,"The ratio is 1",status="quote_truncates_token",pass_=False)
case("en_percent_word","en",5,"The estimate is 20 percent.",["20%"])
case("en_percent_not_bare","en",5,"The estimate is 20 percent.",["20"],pass_=False)
case("en_magnitude","en",5,"The fund totals 5 million.",["5 million"])
case("en_magnitude_not_bare","en",5,"The fund totals 5 million.",["5"],pass_=False)
case("en_points_vs_rate","en",5,"The change is 3 percentage points.",["3%"],pass_=False)
case("en_points_alias","en",5,"The change is 3 percentage points.",["3个百分点"])
case("zh_width","zh",1,"合格率为85.5%。",["85.5%"])
case("zh_thousands","zh",1,"项目共有1,200名志愿者",["1200名"])
case("zh_budget","zh",1,"预算为12.5万元。",["12.5万元"])
case("zh_scale_changed","zh",1,"预算为12.5万元。",["12.5元"],pass_=False)
case("zh_currency_wrong","zh",1,"预算为12.5万元。",["12.5亿元"],pass_=False)
case("zh_wrong_page","zh",2,"合格率为85.5%。",["85.5%"],"wrong_page",False)
case("zh_fake_quote","zh",2,"项目共有1000名志愿者。",status="quote_not_found",pass_=False)
case("zh_repeat","zh",1,"所有数据未经最终审计。")
case("zh_cjk_whitespace","zh",3,"楚河汉界是示例文本。")
case("zh_negative","zh",3,"材料的目标温度为−3.5°C",["-3.5°C"])
case("zh_positive_wrong_quote","zh",3,"材料的目标温度为−3.5°C",["3.5°C"],pass_=False)
case("zh_crowd","zh",3,"报告记录了2万人参与。",["2万人"])
case("zh_convert_not_assumed","zh",3,"报告记录了2万人参与。",["20000人"],pass_=False)
case("zh_amount_spacing","zh",3,"金额为 300 元。",["300元"])
case("zh_blank","zh",4,"所有数据未经最终审计。",status="unreadable_page",pass_=False)
case("zh_count_punctuation","zh",5,"样本总数为 123。",["123"])
case("zh_bad_group","zh",5,"误填的数字为12,34。",["34"],pass_=False)
case("zh_partial_percent","zh",5,"误填的数字为12,34。变化为120",status="quote_truncates_token",pass_=False)
case("zh_date_fragment","zh",5,"日期为2027-01-01。",["2027"],pass_=False)
case("zh_unsupported","zh",5,"处理速率为20 GBps。",["20GB"],pass_=False)
# Statement-level numeric checks: the first AI may omit a number from the
# optional citation numbers array. These cases test automatic detection.
def statement(id,doc,page,quote,text,pass_,why=""):
    case(id,doc,page,quote,(),pass_=pass_,why=why)
    claims[-1]["statement"]=text
statement("statement_en_true","en",1,"The response rate was 25%.","The reported rate is 25%.",True)
statement("statement_en_omitted_value","en",1,"The response rate was 25%.","The reported rate is 35%.",False)
statement("statement_en_wrong_unit","en",1,"The sample dose was 12.5 mg.","The dose is 12.5 kg.",False)
statement("statement_en_wrong_sign","en",4,"The measured temperature was −3.5°C.","The temperature is 3.5°C.",False)
statement("statement_en_unknown_date","en",4,"The date is 2027-01-01.","The date is 2027-01-01.",False,"date format intentionally unsupported")
statement("statement_en_identifier","en",4,"The record ID was AB120.","The identifier is AB120.",False,"identifier fragments aren't silently verified")
statement("statement_en_currency","en",1,"The annual budget was USD 1,200.","Budget: USD 1200.",True)
statement("statement_zh_true","zh",1,"预算为12.5万元。","预算是12.5万元。",True)
statement("statement_zh_unlisted_wrong","zh",1,"预算为12.5万元。","预算是12.5元。",False)
statement("statement_zh_wrong_scale","zh",3,"报告记录了2万人参与。","共有20000人参与。",False,"different units need human conversion")
statement("statement_zh_correct_width","zh",1,"合格率为85.5%。","合格率８５．５％。",True)
statement("statement_zh_same_page_other_number","zh",1,"预算为12.5万元。","合格率为85.5%。",False,"elsewhere on the page is not the quoted evidence")
save(ROOT/"claims.json",{"schema":"doc-evidence-claims/1","claims":claims})
save(ROOT/"expected.json",expected)
