"""Define manual contrastive labels from real, public source PDFs.

Run this separately from the verifier. These examples were authored after
v0.2.0 was built, before scoring, on public downloaded documents. This is
a maintainer-authored post-development check, not an independent study.
"""
from pathlib import Path
import json
import hashlib
ROOT=Path(__file__).resolve().parent

def save(path,data):
    path.write_text(json.dumps(data,ensure_ascii=False,indent=2)+"\n",encoding="utf-8",newline="\n")

claims=[]; labels={}
def add(id,doc,page,quote,statement,expected,reason,numbers=None):
    citations=[{"document":doc,"page":page,"quote":quote}]
    if numbers is not None: citations[0]["numbers"]=numbers
    claims.append({"id":id,"statement":statement,"citations":citations})
    labels[id]={"expected_pass":expected,"reason":reason}

# NIST SP 365, 2024: use only short table excerpts from the government
# publication. Physical PDF page positions include front/back card pages.
a="in inch 2.54 centimeter cm"
b="m meter 3.28 foot ft"
c="mL milliliter 0.03 fluid ounce fl oz"
add("nist-01","nist",1,a,"The listed factor is 2.54.",True,"literal and value match")
add("nist-02","nist",2,a,"The listed factor is 2.54.",False,"wrong side of the card")
add("nist-03","nist",1,a,"The listed factor is 2.45.",False,"changed numeric literal")
add("nist-04","nist",1,"in inch 2.45 centimeter cm","The factor is 2.45.",False,"fabricated quote")
add("nist-05","nist",2,b,"The listed factor is 3.28.",True,"literal and value match")
add("nist-06","nist",2,b,"The listed factor is 3.28 ft.",False,"table unit is not adjacent in the supported lexical format; needs review, not a truth verdict")
add("nist-07","nist",2,c,"The listed factor is 0.03.",True,"literal and value match")
add("nist-08","nist",2,"mL milliliter 0.0","The factor is 0.0.",False,"literal cut into another numeric token")

# NASA Mars 2020 press kit, February 2021; factual historical quotes,
# not current mission status. No images, logos or third-party content.
a="Mass: About 10% that of Earth"
b="Gravity: About 38% as strong as Earth’s"
c="19 cameras on the rover"
add("mars-01","mars",15,a,"The document states about 10%.",True,"literal and value match")
add("mars-02","mars",14,a,"The document states about 10%.",False,"wrong physical page")
add("mars-03","mars",15,a,"The document states about 100%.",False,"wrong numeric literal")
add("mars-04","mars",15,a,"The document states about 10.",False,"percentage unit missing")
add("mars-05","mars",15,b,"The quoted value is 38%.",True,"literal and value match")
add("mars-06","mars",15,"Gravity: About 39% as strong as Earth’s","The quoted value is 39%.",False,"fabricated quote")
add("mars-07","mars",14,c,"The quoted count is 19.",True,"literal and value match")
add("mars-08","mars",14,c,"The quoted count is 9.",False,"changed count, not another value in the page")

# CFPB toolkit Chinese translation: narrow historical document excerpts,
# not financial advice. Physical PDF page 52 differs from printed page 50.
a="公司有 15 天時間作出回應"
b="需要長達 60 天才能向您和 CFPB 作出最終回應"
c="請撥打 211 號碼或當地緊急援助中心"
add("zh-01","cfpb-zh",52,a,"文件描述的時間是15天。",True,"literal and unit match")
add("zh-02","cfpb-zh",50,a,"文件描述的時間是15天。",False,"printed page number instead of physical PDF page")
add("zh-03","cfpb-zh",52,a,"文件描述的時間是5天。",False,"changed number")
add("zh-04","cfpb-zh",52,b,"文件描述的時間是60天。",True,"literal and unit match")
add("zh-05","cfpb-zh",52,b,"文件描述的時間是60。",False,"omitted day unit")
add("zh-06","cfpb-zh",40,c,"文件列出的號碼是211。",True,"line-wrapped Chinese quote, literal numeric token")
add("zh-07","cfpb-zh",100,a,"文件描述的時間是15天。",False,"page has no extractable text")
add("zh-08","cfpb-zh",52,"公司有 50 天時間作出回應","文件描述的時間是50天。",False,"fabricated quote")

save(ROOT/"claims.json",{"schema":"doc-evidence-claims/1","claims":claims})
save(ROOT/"labels.json",labels)
print("Frozen manual contrastive labels:", len(labels))
