import json
import zipfile

z = zipfile.ZipFile(r"E:\大肥鱼\CETS\download\cet4.apk")
s = z.read("assets/www/data/content.js").decode("utf-8")
print("content.js chars:", len(s))
print("has new phrase:", "be committed to" in s)
body = s.split("=", 1)[1].strip().rstrip(";")
j = json.loads(body)
print("v:", j["v"], "words:", len(j["words"]), "phrases:", len(j["phrases"]),
      "syn:", len(j["syn"]), "plan:", len(j["plan"]), "tips:", len(j["tips"]))
print("apk entries:", len(z.namelist()))
print("dex bytes:", z.getinfo("classes.dex").file_size)