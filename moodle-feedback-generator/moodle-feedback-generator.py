import pandas as pd

baseXML = """<?xml version="1.0" encoding="UTF-8" ?>
<FEEDBACK VERSION="200701" COMMENT="XML-Importfile for mod/feedback">
     <ITEMS>
     </ITEMS>
</FEEDBACK>
"""

headerItem = """<ITEM TYPE="label" REQUIRED="0">
               <ITEMID>
                    <![CDATA[36939]]>
               </ITEMID>
               <ITEMTEXT>
                    <![CDATA[]]>
               </ITEMTEXT>
               <ITEMLABEL>
                    <![CDATA[]]>
               </ITEMLABEL>
               <PRESENTATION>
                    <![CDATA[<div>
    <h4></h4></div><div><span>Take enough time to review the cooperation with your colleagues. Give feedback as appropriate and fair as possible, and always put yourself in the role of your colleagues (Product Owner, Scrum Master, DevOps Engineer, Developer, including Lead Developer). Your evaluation is&nbsp;</span><strong>not anonymous</strong>&nbsp;but&nbsp;<strong>only visible to the lecture team</strong>&nbsp;and never to your teammates.<br></div><div><br></div><div>There are two questions per team member.</div><div><br></div><div><strong>Note:&nbsp;</strong>Once submitted, you can not edit this evaluation anymore.</div><div><div><br></div></div>]]>
               </PRESENTATION>
               <OPTIONS>
                    <![CDATA[]]>
               </OPTIONS>
               <DEPENDITEM>
                    <![CDATA[0]]>
               </DEPENDITEM>
               <DEPENDVALUE>
                    <![CDATA[]]>
               </DEPENDVALUE>
          </ITEM>
"""

linebreakItem = """<ITEM TYPE="pagebreak" REQUIRED="0">
               <ITEMID>
                    <![CDATA[36942]]>
               </ITEMID>
               <ITEMTEXT>
                    <![CDATA[]]>
               </ITEMTEXT>
               <ITEMLABEL>
                    <![CDATA[]]>
               </ITEMLABEL>
               <PRESENTATION>
                    <![CDATA[]]>
               </PRESENTATION>
               <OPTIONS>
                    <![CDATA[]]>
               </OPTIONS>
               <DEPENDITEM>
                    <![CDATA[0]]>
               </DEPENDITEM>
               <DEPENDVALUE>
                    <![CDATA[]]>
               </DEPENDVALUE>
          </ITEM>
"""

studentItem1 = """<ITEM TYPE="label" REQUIRED="0">
               <ITEMID>
                    <![CDATA[36945]]>
               </ITEMID>
               <ITEMTEXT>
                    <![CDATA[]]>
               </ITEMTEXT>
               <ITEMLABEL>
                    <![CDATA[]]>
               </ITEMLABEL>
               <PRESENTATION>
                    <![CDATA[<h4>Evaluation for team member <strong><span>{}</span></strong></h4>
<div>Evaluate the overall participation of your team colleagues according to her/his participation in the team project, response time, engagement, motivation and overall contribution. Give feedback as appropriate and fair as possible and always put
yourself in the role of your colleagues (Product Owner, Scrum Master, DevOps Engineer, Developer, or Lead Developer).<br></div>
<div><br></div>
<div>Select <strong>Not present</strong> if your colleague did not show up at all and select <strong>No answer (that is me)</strong> if you are reading your own name at the evaluation (evaluation results for yourself will be ignored).<br></div>]]>
               </PRESENTATION>
               <OPTIONS>
                    <![CDATA[]]>
               </OPTIONS>
               <DEPENDITEM>
                    <![CDATA[0]]>
               </DEPENDITEM>
               <DEPENDVALUE>
                    <![CDATA[]]>
               </DEPENDVALUE>
          </ITEM>
"""

studentItem2 = """<ITEM TYPE="multichoice" REQUIRED="1">
               <ITEMID>
                    <![CDATA[36948]]>
               </ITEMID>
               <ITEMTEXT>
                    <![CDATA[Overall participation for {} in Release {}]]>
               </ITEMTEXT>
               <ITEMLABEL>
                    <![CDATA[]]>
               </ITEMLABEL>
               <PRESENTATION>
                    <![CDATA[d>>>>>Not present
|Unacceptable
|Needs improvement
|Acceptable
|Good
|Excellent
|No answer (that is me)]]>
               </PRESENTATION>
               <OPTIONS>
                    <![CDATA[h]]>
               </OPTIONS>
               <DEPENDITEM>
                    <![CDATA[0]]>
               </DEPENDITEM>
               <DEPENDVALUE>
                    <![CDATA[]]>
               </DEPENDVALUE>
          </ITEM>
"""

df = pd.read_csv("teams.csv", encoding="utf-8")
teamIds = df["team"].unique()
# create a file for each team with the students in the team
for team in teamIds:
    students = df[df["team"] == team]

    items = headerItem

    for index, student in students.iterrows():
        fullname = (
            student["first_name"]
            + " "
            + student["last_name"]
            + " ("
            + student["role"]
            + ")"
        )
        items += "\n" + studentItem1.format(fullname)
        items += "\n" + studentItem2.format(fullname, 1)
        items += "\n" + studentItem2.format(fullname, 2)
        items += "\n" + linebreakItem

    with open(f"feedback_{team}.xml", "w", encoding="utf-8") as f:
        f.write(
            baseXML.replace(
                "<ITEMS>\n     </ITEMS>", "<ITEMS>\n" + items + "\n</ITEMS>"
            )
        )
