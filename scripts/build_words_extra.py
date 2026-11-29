# -*- coding: utf-8 -*-
"""生成 data/words_extra.json（320 条四级扩充词库）并自检。"""
import json, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SEEDS = os.path.join(ROOT, "scripts", "_seeds.json")
OUT = os.path.join(ROOT, "data", "words_extra.json")

# (w, p, z, e, t, l)
R = []


def add(t, items):
    for w, p, z, e, l in items:
        R.append({"w": w, "p": p, "z": z, "e": e, "t": t, "l": l})


# ---------------- tech 27 ----------------
add("tech", [
    ("automation", "n.", "自动化；自动化技术（automation of routine work 常规工作自动化）",
     "Automation has replaced many repetitive tasks in modern factories.", 2),
    ("wearable", "adj./n.", "可穿戴的；可穿戴设备（wearable devices 可穿戴设备）",
     "Wearable devices can track your heart rate all day.", 2),
    ("password", "n.", "密码（set a strong password 设置高强度密码）",
     "Never share your password with anyone you do not trust.", 1),
    ("update", "v./n.", "更新、升级（update the software 更新软件）",
     "The app will update itself when you connect to Wi-Fi.", 1),
    ("download", "v.", "下载（download a file 下载文件）",
     "You can download the whole textbook in a few seconds.", 2),
    ("software", "n.", "软件（install the software 安装软件）",
     "The new software makes it easier to edit photos.", 1),
    ("browse", "v.", "浏览（browse the Internet 上网浏览）",
     "I often browse news websites during my morning commute.", 1),
    ("search engine", "n.", "搜索引擎（search engine results 搜索结果）",
     "Every search engine now offers an AI answer box.", 2),
    ("self-driving", "adj.", "自动驾驶的（self-driving cars 自动驾驶汽车）",
     "Self-driving cars may reduce accidents caused by human error.", 2),
    ("drone", "n.", "无人机（deliver goods by drone 用无人机送货）",
     "The company uses drones to deliver medicine to remote villages.", 2),
    ("satellite", "n.", "卫星（launch a satellite 发射卫星）",
     "Satellites help scientists monitor the melting ice sheets.", 1),
    ("spacecraft", "n.", "航天器、宇宙飞船（a manned spacecraft 载人飞船）",
     "The spacecraft landed safely after a seven-month journey to Mars.", 2),
    ("launch", "v./n.", "发射；推出（launch a product 推出产品）",
     "China plans to launch another space station module next year.", 1),
    ("navigation", "n.", "导航（navigation system 导航系统）",
     "The navigation system failed, so we used an old map.", 2),
    ("facial recognition", "n.", "人脸识别（facial recognition technology 人脸识别技术）",
     "Facial recognition lets passengers board the train without a ticket.", 2),
    ("cutting-edge", "adj.", "尖端的、前沿的（cutting-edge technology 前沿技术）",
     "The lab is famous for its cutting-edge research on batteries.", 2),
    ("chatbot", "n.", "聊天机器人（an AI chatbot 人工智能聊天机器人）",
     "The chatbot answered my questions about the refund policy.", 2),
    ("cloud computing", "n.", "云计算（cloud computing services 云服务）",
     "Cloud computing allows small firms to store huge amounts of data.", 2),
    ("simulate", "v.", "模拟（simulate real conditions 模拟真实条件）",
     "Pilots use software to simulate difficult landing conditions.", 1),
    ("sensor", "n.", "传感器（a motion sensor 运动传感器）",
     "A small sensor in the room adjusts the temperature automatically.", 2),
    ("chip", "n.", "芯片（computer chips 电脑芯片）",
     "The country is investing heavily in making its own chips.", 1),
    ("portable", "adj.", "便携的（a portable charger 便携充电器）",
     "This portable speaker fits easily into my backpack.", 1),
    ("compatible", "adj.", "兼容的（be compatible with 与……兼容）",
     "The old printer is not compatible with the new system.", 1),
    ("back up", "phr.", "备份（back up important files 备份重要文件）",
     "Remember to back up your files before the exam.", 1),
    ("opt out", "phr.", "选择退出、不参与（opt out of the service 退出该服务）",
     "Users can opt out of personalized ads at any time.", 2),
    ("log in", "phr.", "登录（log in to the account 登录账号）",
     "You must log in again after changing your password.", 2),
    ("sign up", "phr.", "注册、报名（sign up for a trial 注册试用）",
     "New users can sign up with a phone number only.", 2),
])

# ---------------- edu 27 ----------------
add("edu", [
    ("credit", "n.", "学分；信用（earn three credits 修得三个学分）",
     "This course is worth three credits and meets twice weekly.", 1),
    ("freshman", "n.", "大一新生（a freshman student 大一新生）",
     "Every freshman must attend the welcome meeting on Monday.", 1),
    ("enroll", "v.", "注册、报名（enroll in a course 选修一门课）",
     "Over two hundred students enrolled in the online writing course.", 1),
    ("attendance", "n.", "出勤、出席（class attendance 出勤情况）",
     "Class attendance counts for ten percent of your final grade.", 1),
    ("absent", "adj.", "缺席的（be absent from class 缺课）",
     "She was absent from class for two weeks after surgery.", 1),
    ("presentation", "n.", "课堂展示、演讲（give a presentation 做展示）",
     "My group will give a presentation on climate policy tomorrow.", 1),
    ("seminar", "n.", "研讨课（a weekly seminar 每周研讨课）",
     "The seminar allows students to discuss the readings freely.", 2),
    ("plagiarism", "n.", "抄袭、剽窃（avoid plagiarism 避免抄袭）",
     "Copying a paragraph without citation is considered plagiarism.", 2),
    ("cite", "v.", "引用（cite a source 引用来源）",
     "You must cite every source you use in the paper.", 2),
    ("reference", "n.", "参考；参考文献（reference books 参考书）",
     "The library keeps reference books on the second floor.", 1),
    ("revise", "v.", "修改；复习（revise the essay 修改论文）",
     "I need one more day to revise my final essay.", 2),
    ("draft", "n./v.", "草稿；起草（the first draft 初稿）",
     "Send me the first draft before Friday afternoon.", 1),
    ("outline", "n./v.", "提纲、概要（write an outline 写提纲）",
     "A clear outline makes the writing process much easier.", 1),
    ("vocabulary", "n.", "词汇、词汇量（build vocabulary 扩充词汇）",
     "Reading novels is a pleasant way to build vocabulary.", 1),
    ("bilingual", "adj.", "双语的（a bilingual dictionary 双语词典）",
     "Children in bilingual families often switch languages easily.", 2),
    ("translate", "v.", "翻译（translate into English 译成英语）",
     "It is hard to translate these poems without losing beauty.", 1),
    ("literature", "n.", "文学；文献（English literature 英国文学）",
     "She studies modern literature and writes short stories.", 1),
    ("laboratory", "n.", "实验室（a chemistry laboratory 化学实验室）",
     "Students must wear glasses inside the chemistry laboratory.", 1),
    ("experiment", "n./v.", "实验（carry out an experiment 做实验）",
     "The team repeated the experiment to check the result.", 1),
    ("peer", "n.", "同龄人、同伴（peer pressure 同辈压力）",
     "Teenagers often care more about peer opinions than advice.", 1),
    ("mentor", "n./v.", "导师、指导者（a research mentor 科研导师）",
     "A good mentor helps you choose courses and plan ahead.", 2),
    ("feedback", "n.", "反馈（give feedback on 对……给出反馈）",
     "The teacher gave detailed feedback on every student's draft.", 1),
    ("assess", "v.", "评估（assess students' progress 评估学生进步）",
     "Teachers assess progress through quizzes and short essays.", 1),
    ("literacy", "n.", "读写能力、素养（digital literacy 数字素养）",
     "Digital literacy is now as important as reading skills.", 2),
    ("hand in", "phr.", "上交、提交（hand in the paper 交论文）",
     "Please hand in your report before the end of class.", 1),
    ("drop out", "phr.", "退学、辍学（drop out of school 辍学）",
     "He dropped out of college to start his own company.", 2),
    ("catch up on", "phr.", "补上、赶上（catch up on reading 补上阅读）",
     "I spent the weekend catching up on my reading.", 2),
])

# ---------------- env 27 ----------------
add("env", [
    ("greenhouse gas", "n.", "温室气体（cut greenhouse gases 减少温室气体）",
     "Cutting greenhouse gases requires action from every country.", 1),
    ("deforestation", "n.", "森林砍伐（large-scale deforestation 大规模伐林）",
     "Deforestation destroys habitats and speeds up climate change.", 2),
    ("soil", "n.", "土壤（rich soil 肥沃的土壤）",
     "Heavy rain washed away the rich soil on the hills.", 2),
    ("erosion", "n.", "侵蚀、流失（soil erosion 水土流失）",
     "Tree roots protect the land from serious soil erosion.", 2),
    ("glacier", "n.", "冰川（melting glaciers 消融的冰川）",
     "Melting glaciers raise sea levels around the whole world.", 2),
    ("melt", "v.", "融化（melt away 消融）",
     "The ice sheets melt faster than scientists once expected.", 2),
    ("sea level", "n.", "海平面（rising sea levels 上升的海平面）",
     "Rising sea levels threaten cities along the eastern coast.", 1),
    ("atmosphere", "n.", "大气层；氛围（the upper atmosphere 高层大气）",
     "Burning coal releases harmful gases into the atmosphere.", 1),
    ("toxic", "adj.", "有毒的（toxic waste 有毒废物）",
     "The factory was fined for dumping toxic waste nearby.", 1),
    ("chemical", "n./adj.", "化学品；化学的（harmful chemicals 有害化学物质）",
     "Farmers use fewer chemicals on these organic vegetables.", 1),
    ("shortage", "n.", "短缺（a water shortage 缺水）",
     "A serious water shortage hit the northern region last summer.", 1),
    ("natural resources", "n.", "自然资源（protect natural resources 保护自然资源）",
     "The region is rich in natural resources such as coal.", 1),
    ("preserve", "v.", "保护、保存（preserve the environment 保护环境）",
     "Local people work hard to preserve the old forest.", 1),
    ("wildlife", "n.", "野生动植物（wildlife protection 野生动植物保护）",
     "New roads often divide wildlife into small isolated groups.", 1),
    ("biodiversity", "n.", "生物多样性（loss of biodiversity 生物多样性丧失）",
     "Protecting wetlands is the key to maintaining biodiversity.", 2),
    ("wetland", "n.", "湿地（a protected wetland 受保护的湿地）",
     "These wetlands provide food and shelter for migrating birds.", 2),
    ("marine", "adj.", "海洋的（marine life 海洋生物）",
     "Plastic bags cause serious damage to marine life.", 2),
    ("smog", "n.", "雾霾（heavy smog 严重雾霾）",
     "Heavy smog forced schools to close for three days.", 1),
    ("nuclear", "adj.", "核能的、核的（nuclear power 核电）",
     "The country plans to build more nuclear power stations.", 1),
    ("footprint", "n.", "足迹（carbon footprint 碳足迹）",
     "Flying less is the quickest way to shrink your carbon footprint.", 1),
    ("packaging", "n.", "包装（excessive packaging 过度包装）",
     "Shops should use less plastic packaging for fresh food.", 2),
    ("biodegradable", "adj.", "可生物降解的（biodegradable bags 可降解袋）",
     "These biodegradable bags break down within a few months.", 2),
    ("dispose of", "phr.", "处理、丢弃（dispose of waste 处理垃圾）",
     "Never dispose of batteries with ordinary kitchen waste.", 1),
    ("run out of", "phr.", "用完、耗尽（run out of water 水用完了）",
     "Many cities could run out of water within decades.", 1),
    ("phase out", "phr.", "逐步淘汰（phase out coal 逐步淘汰煤炭）",
     "Several countries will phase out coal by 2035.", 2),
    ("take action", "phr.", "采取行动（take action on climate change 对气候变化采取行动）",
     "Governments must take action before the damage is permanent.", 1),
    ("in the wake of", "phr.", "在……之后、随……而来（in the wake of the flood 洪水过后）",
     "In the wake of the flood, volunteers rebuilt the village.", 2),
])

# ---------------- health 27 ----------------
add("health", [
    ("hygiene", "n.", "卫生（personal hygiene 个人卫生）",
     "Good personal hygiene helps prevent the spread of infection.", 1),
    ("outbreak", "n.", "爆发、突然发生（an outbreak of flu 流感爆发）",
     "The school closed early after an outbreak of flu.", 1),
    ("epidemic", "n.", "流行病（a flu epidemic 流感流行）",
     "Health officials warned that an epidemic could spread quickly.", 1),
    ("pandemic", "n.", "大流行病（during the pandemic 疫情期间）",
     "Many habits formed during the pandemic are still with us.", 1),
    ("virus", "n.", "病毒（catch a virus 感染病毒）",
     "The virus spreads easily in crowded indoor spaces.", 1),
    ("bacteria", "n.", "细菌（harmful bacteria 有害细菌）",
     "Some bacteria in the gut actually help us digest food.", 2),
    ("transmit", "v.", "传播、传染（transmit disease 传播疾病）",
     "Mosquitoes can transmit serious diseases in warm climates.", 2),
    ("quarantine", "n./v.", "隔离、检疫（stay in quarantine 隔离观察）",
     "Travellers had to stay in quarantine for two weeks.", 2),
    ("keep fit", "phr.", "保持健康（keep fit by running 通过跑步保持健康）",
     "She runs every morning to keep fit and clear her mind.", 1),
    ("emergency", "n.", "紧急情况；急诊（in an emergency 紧急情况下）",
     "Call this number in an emergency and stay calm.", 1),
    ("prescription", "n.", "处方（write a prescription 开处方）",
     "The doctor wrote a prescription for a mild painkiller.", 2),
    ("side effect", "n.", "副作用（serious side effects 严重副作用）",
     "This medicine may cause sleepiness as a side effect.", 1),
    ("allergy", "n.", "过敏（a food allergy 食物过敏）",
     "She has a serious allergy to nuts and seafood.", 2),
    ("fatigue", "n.", "疲劳、疲乏（mental fatigue 精神疲劳）",
     "Constant screen use can lead to serious mental fatigue.", 1),
    ("injury", "n.", "受伤、损伤（a knee injury 膝伤）",
     "Proper warm-up exercises reduce the risk of injury.", 1),
    ("check-up", "n.", "体检（a regular check-up 定期体检）",
     "A yearly check-up can catch problems at an early stage.", 1),
    ("calorie", "n.", "卡路里、热量（burn calories 消耗热量）",
     "Walking to class every day burns a few hundred calories.", 1),
    ("protein", "n.", "蛋白质（rich in protein 富含蛋白质）",
     "Beans and eggs are cheap sources of protein.", 2),
    ("organic", "adj.", "有机的（organic food 有机食品）",
     "Organic vegetables usually cost more than ordinary ones.", 2),
    ("overweight", "adj.", "超重的（be overweight 体重超标）",
     "Doctors warn that overweight children may face heart problems.", 1),
    ("fitness", "n.", "健身、健康（a fitness centre 健身中心）",
     "She joined a fitness centre to relieve work pressure.", 1),
    ("meditation", "n.", "冥想（daily meditation 每日冥想）",
     "Ten minutes of meditation helps me focus before exams.", 2),
    ("resilience", "n.", "韧性、恢复力（build resilience 增强韧性）",
     "Talking to friends helps students build emotional resilience.", 2),
    ("counseling", "n.", "心理咨询、辅导（seek counseling 寻求心理辅导）",
     "More universities now offer free counseling to students.", 2),
    ("self-esteem", "n.", "自尊、自信（low self-esteem 自尊心低）",
     "Constant comparison with others on social media lowers self-esteem.", 2),
    ("cope with", "phr.", "应对、处理（cope with stress 应对压力）",
     "Exercise is one of the best ways to cope with stress.", 1),
    ("come down with", "phr.", "患上（come down with a cold 得了感冒）",
     "I came down with a bad cold before the final exam.", 2),
])

# ---------------- work 27 ----------------
add("work", [
    ("career", "n.", "职业、生涯（career development 职业发展）",
     "Choosing a career is harder than most graduates expect.", 1),
    ("occupation", "n.", "职业（a skilled occupation 技术性职业）",
     "Nursing is a demanding occupation that requires patience.", 1),
    ("internship", "n.", "实习（a summer internship 暑期实习）",
     "A summer internship taught me how offices really work.", 1),
    ("freelance", "adj./v.", "自由职业的（a freelance writer 自由撰稿人）",
     "He works as a freelance designer for three companies.", 2),
    ("workplace", "n.", "工作场所（a healthy workplace 健康的工作环境）",
     "A friendly workplace makes people far more productive.", 1),
    ("staff", "n.", "全体员工（train the staff 培训员工）",
     "The company trains its staff on new tools every year.", 1),
    ("hire", "v.", "雇用（hire new staff 招聘新员工）",
     "The firm plans to hire twenty engineers this spring.", 1),
    ("dismiss", "v.", "解雇；驳回（be dismissed for 因……被解雇）",
     "He was dismissed for repeatedly missing work deadlines.", 2),
    ("lay off", "phr.", "裁员、解雇（be laid off 被裁员）",
     "The factory laid off many workers when demand fell.", 1),
    ("resign", "v.", "辞职（resign from the post 辞去职务）",
     "She resigned from her post to care for her parents.", 2),
    ("vacancy", "n.", "空缺、空职（fill a vacancy 填补空缺）",
     "The hotel has three vacancies for night staff.", 2),
    ("qualification", "n.", "资格、资历（professional qualifications 专业资格）",
     "The job requires a teaching qualification and two years' experience.", 2),
    ("productivity", "n.", "生产率、效率（raise productivity 提高生产率）",
     "Short breaks actually raise productivity during long working days.", 1),
    ("workload", "n.", "工作量（a heavy workload 沉重的工作量）",
     "A heavy workload leaves little time for family life.", 1),
    ("overtime", "n./adv.", "加班（work overtime 加班）",
     "Staff who work overtime should be paid extra.", 1),
    ("negotiate", "v.", "谈判、协商（negotiate a contract 谈合同）",
     "Unions negotiate wages with the management every year.", 1),
    ("contract", "n./v.", "合同；签约（sign a contract 签合同）",
     "Read the contract carefully before you sign anything.", 1),
    ("teamwork", "n.", "团队合作（good teamwork 良好的团队合作）",
     "Good teamwork matters more than individual talent here.", 1),
    ("leadership", "n.", "领导力、领导（strong leadership 强有力的领导）",
     "Strong leadership kept the project on schedule during the crisis.", 1),
    ("enterprise", "n.", "企业、事业（a private enterprise 私营企业）",
     "Small enterprises create most of the new jobs locally.", 2),
    ("client", "n.", "客户（meet a client 见客户）",
     "I have to meet an important client at nine.", 1),
    ("manufacture", "v./n.", "制造、生产（manufacture goods 制造商品）",
     "The factory manufactures parts for electric vehicles in three provinces.", 1),
    ("supply", "n./v.", "供应、供给（supply and demand 供需）",
     "Rising demand has outpaced the supply of skilled workers.", 1),
    ("inflation", "n.", "通货膨胀（control inflation 控制通胀）",
     "Inflation made everyday food far more expensive last year.", 1),
    ("make a living", "phr.", "谋生（make a living by doing 靠做……谋生）",
     "Many young people make a living from short videos.", 1),
    ("job market", "n.", "就业市场（a tight job market 紧张的就业市场）",
     "The job market for language graduates is getting tighter.", 2),
    ("work from home", "phr.", "居家办公（work from home twice a week 每周居家办公两天）",
     "Nearly half the staff now work from home twice weekly.", 2),
])

# ---------------- culture 27 ----------------
add("culture", [
    ("folklore", "n.", "民俗、民间传说（Chinese folklore 中国民间传说）",
     "These songs come from the folklore of southern villages.", 2),
    ("calligraphy", "n.", "书法（Chinese calligraphy 中国书法）",
     "He practises calligraphy every evening with a brush.", 2),
    ("porcelain", "n.", "瓷器（fine porcelain 精美瓷器）",
     "This museum displays porcelain from the Ming Dynasty.", 2),
    ("artifact", "n.", "文物、手工制品（ancient artifacts 古代文物）",
     "The exhibition shows artifacts found along the Silk Road.", 2),
    ("relic", "n.", "遗迹、遗物（a cultural relic 文物古迹）",
     "Volunteers help protect cultural relics in old towns.", 2),
    ("monument", "n.", "纪念碑、古迹（a national monument 国家古迹）",
     "The stone monument marks the site of an ancient school.", 2),
    ("temple", "n.", "寺庙（an ancient temple 古寺）",
     "Tourists are asked to keep quiet inside the temple.", 2),
    ("restore", "v.", "修复、恢复（restore an old building 修复老建筑）",
     "Workers spent two years restoring the wooden bridge.", 2),
    ("inherit", "v.", "继承（inherit a tradition 继承传统）",
     "She inherited her grandmother's love of paper cutting.", 1),
    ("descendant", "n.", "后代、子孙（a descendant of 的后代）",
     "Many villagers are descendants of the early settlers.", 2),
    ("legend", "n.", "传说、传奇（an old legend 古老传说）",
     "An old legend explains the name of the lake.", 2),
    ("proverb", "n.", "谚语（an old proverb 古老谚语）",
     "My grandfather often quotes a proverb about patience.", 2),
    ("dialect", "n.", "方言（a local dialect 地方方言）",
     "Young people increasingly cannot speak the local dialect.", 2),
    ("costume", "n.", "服饰、戏服（traditional costume 传统服饰）",
     "Dancers wore traditional costume for the opening ceremony.", 2),
    ("etiquette", "n.", "礼仪（table etiquette 餐桌礼仪）",
     "Learning basic table etiquette helps at formal dinners.", 2),
    ("ceremony", "n.", "仪式、典礼（a wedding ceremony 婚礼）",
     "The tea ceremony lasted nearly an hour and felt very formal.", 1),
    ("reunion", "n.", "团聚、重聚（a family reunion 家庭团聚）",
     "The Spring Festival reunion dinner matters to every family.", 1),
    ("hospitality", "n.", "好客、款待（warm hospitality 热情好客）",
     "The warm hospitality of the villagers surprised us.", 2),
    ("multicultural", "adj.", "多元文化的（a multicultural society 多元文化社会）",
     "London is a multicultural city with hundreds of languages.", 2),
    ("mainstream", "n./adj.", "主流（the mainstream culture 主流文化）",
     "Street dance has moved into the cultural mainstream.", 1),
    ("norm", "n.", "规范、常态（social norms 社会规范）",
     "Social norms differ greatly between rural and city life.", 2),
    ("stereotype", "n.", "刻板印象（a cultural stereotype 文化刻板印象）",
     "Films often repeat an old stereotype about village life.", 1),
    ("prejudice", "n.", "偏见（overcome prejudice 克服偏见）",
     "Travel can help young people overcome national prejudice.", 1),
    ("date back to", "phr.", "追溯到（date back to the Tang Dynasty 追溯到唐代）",
     "The wall paintings date back to the twelfth century.", 1),
    ("pass down", "phr.", "传承、流传（pass down from generation to generation 代代相传）",
     "Skills like weaving were passed down from mother to daughter.", 1),
    ("in honor of", "phr.", "为纪念、为庆祝（in honor of the poet 为纪念诗人）",
     "People eat special cakes in honor of the moon.", 2),
    ("way of life", "phr.", "生活方式（a traditional way of life 传统生活方式）",
     "Fishing villages have kept a traditional way of life.", 2),
])

# ---------------- media 27 ----------------
add("media", [
    ("headline", "n.", "标题、头条（make headlines 成为头条）",
     "The story made headlines in every newspaper that week.", 1),
    ("coverage", "n.", "报道（media coverage 媒体报道）",
     "Media coverage of the accident focused on the injured children.", 1),
    ("editor", "n.", "编辑（the chief editor 主编）",
     "The editor cut three paragraphs to save space.", 2),
    ("press", "n.", "新闻界、报界（the press 新闻媒体）",
     "The press were not allowed inside the meeting room.", 1),
    ("outlet", "n.", "媒体机构、渠道（a news outlet 新闻机构）",
     "Several news outlets reported the discovery within hours.", 2),
    ("censorship", "n.", "审查（strict censorship 严格审查）",
     "Online platforms face new rules about content censorship.", 2),
    ("follower", "n.", "粉丝、关注者（gain followers 涨粉）",
     "She gained a million followers by sharing study tips.", 1),
    ("influencer", "n.", "网红、有影响力者（social media influencers 网红）",
     "Many brands now pay influencers to test their products.", 2),
    ("livestream", "n./v.", "直播（watch a livestream 看直播）",
     "Farmers sell fruit directly through a nightly livestream.", 2),
    ("short video", "n.", "短视频（short video apps 短视频应用）",
     "Short video apps help small museums reach young visitors.", 1),
    ("scroll", "v.", "滑动（屏幕）、刷（scroll through 刷）",
     "I scroll through my phone before falling asleep.", 2),
    ("column", "n.", "专栏（a weekly column 每周专栏）",
     "He writes a weekly column about city life.", 2),
    ("release", "v./n.", "发布、发行（release a report 发布报告）",
     "The agency released its annual report on Friday.", 1),
    ("announce", "v.", "宣布（announce a plan 宣布计划）",
     "The university announced a new scholarship for rural students.", 1),
    ("claim", "v./n.", "声称、主张（claim that 声称）",
     "Some ads claim that the drink improves memory.", 1),
    ("deny", "v.", "否认（deny the report 否认报道）",
     "The company denied that it had sold personal data.", 1),
    ("clarify", "v.", "澄清、阐明（clarify the facts 澄清事实）",
     "Officials held a briefing to clarify the new rules.", 2),
    ("bias", "n.", "偏见、偏向（media bias 媒体偏见）",
     "Readers should be aware of the bias in every report.", 1),
    ("objective", "adj.", "客观的（an objective view 客观的看法）",
     "A good reporter tries to stay objective about both sides.", 1),
    ("neutral", "adj.", "中立的（remain neutral 保持中立）",
     "State media should remain neutral during local elections.", 2),
    ("credible", "adj.", "可信的（a credible source 可靠来源）",
     "Check whether the website looks credible before sharing.", 2),
    ("verify", "v.", "核实、证实（verify the information 核实信息）",
     "Journalists must verify information before publishing a story.", 1),
    ("scandal", "n.", "丑闻（a political scandal 政治丑闻）",
     "The privacy scandal forced the company to change its rules.", 2),
    ("cyberbullying", "n.", "网络霸凌（fight cyberbullying 打击网络霸凌）",
     "Schools now teach students how to report cyberbullying.", 2),
    ("spread the word", "phr.", "传播消息（spread the word about 传播关于……的消息）",
     "Students spread the word about the free lecture online.", 2),
    ("in the spotlight", "phr.", "受到公众关注（be in the spotlight 备受关注）",
     "The small town was suddenly in the spotlight.", 2),
    ("turn a blind eye to", "phr.", "对……视而不见（turn a blind eye to problems 对问题视而不见）",
     "Platforms cannot turn a blind eye to harmful content.", 2),
])

# ---------------- emo 26 ----------------
add("emo", [
    ("delighted", "adj.", "高兴的（be delighted to do 很高兴做）",
     "I was delighted to hear that you passed the exam.", 1),
    ("annoyed", "adj.", "恼火的（be annoyed with sb. 对某人生气）",
     "She was annoyed with me for arriving so late.", 1),
    ("upset", "adj./v.", "心烦的；使不安（be upset about 因……心烦）",
     "He looked upset after reading the message from his manager.", 1),
    ("relieve", "v.", "缓解、减轻（relieve stress 缓解压力）",
     "A short walk can relieve stress after a long day.", 1),
    ("comfort", "v./n.", "安慰；舒适（comfort a friend 安慰朋友）",
     "Her kind words comforted me during that difficult week.", 1),
    ("supportive", "adj.", "支持的（be supportive of 支持）",
     "My parents have always been supportive of my choices.", 2),
    ("tolerant", "adj.", "宽容的（be tolerant of 容忍）",
     "We should be tolerant of opinions different from ours.", 2),
    ("sincere", "adj.", "真诚的（sincere thanks 衷心感谢）",
     "Please accept my sincere thanks for your help.", 1),
    ("loyal", "adj.", "忠诚的（be loyal to 忠于）",
     "Real friends stay loyal when things become difficult.", 2),
    ("bond", "n./v.", "纽带、联系（a close bond 亲密纽带）",
     "Working together created a strong bond among the players.", 1),
    ("companion", "n.", "同伴、伴侣（a lifelong companion 终生伴侣）",
     "A dog can be a loyal companion for old people.", 2),
    ("conflict", "n./v.", "冲突（resolve a conflict 解决冲突）",
     "Talking openly is the best way to resolve a conflict.", 1),
    ("tension", "n.", "紧张关系、张力（ease tension 缓解紧张）",
     "A joke or two can ease the tension in a room.", 2),
    ("compromise", "n./v.", "妥协、折中（reach a compromise 达成妥协）",
     "Both sides had to compromise to end the argument.", 1),
    ("forgive", "v.", "原谅（forgive sb. for sth. 原谅某人某事）",
     "It took me years to forgive my old classmate.", 1),
    ("regret", "v./n.", "后悔、遗憾（regret doing 后悔做过）",
     "I regret not talking to her before she left.", 1),
    ("guilt", "n.", "内疚；罪责（a sense of guilt 内疚感）",
     "He felt a deep sense of guilt about the accident.", 2),
    ("jealous", "adj.", "嫉妒的（be jealous of 嫉妒）",
     "She was jealous of her sister's success at first.", 2),
    ("humble", "adj.", "谦虚的（remain humble 保持谦虚）",
     "Famous writers often remain humble about their early work.", 2),
    ("optimistic", "adj.", "乐观的（be optimistic about 对……乐观）",
     "Most students are optimistic about finding work after graduation.", 1),
    ("overwhelm", "v.", "使不堪重负、压倒（be overwhelmed by 被……压垮）",
     "Too much advice can overwhelm a new employee.", 1),
    ("exhausted", "adj.", "精疲力竭的（feel exhausted 感到疲惫）",
     "After the night shift she felt completely exhausted.", 1),
    ("reluctant", "adj.", "不情愿的（be reluctant to do 不愿做）",
     "He was reluctant to ask his teacher for help.", 1),
    ("hesitate", "v.", "犹豫（hesitate to do 犹豫做）",
     "Do not hesitate to contact me if you need anything.", 1),
    ("get along with", "phr.", "与……相处（get along with colleagues 与同事相处）",
     "She gets along with almost everyone in her class.", 1),
    ("open up", "phr.", "敞开心扉（open up to sb. 向某人倾诉）",
     "Many boys find it hard to open up about feelings.", 2),
])

# ---------------- gov 26 ----------------
add("gov", [
    ("legislation", "n.", "立法、法规（new legislation 新法规）",
     "New legislation will limit the use of single-use plastic.", 2),
    ("legal", "adj.", "合法的、法律的（take legal action 采取法律行动）",
     "Taking legal action is expensive for most small firms.", 1),
    ("enforce", "v.", "执行、强制实施（enforce a rule 执行规定）",
     "It is hard to enforce a rule nobody understands.", 1),
    ("implement", "v.", "实施、执行（implement a policy 实施政策）",
     "The city will implement the new plan next month.", 1),
    ("supervise", "v.", "监督、管理（supervise the process 监督过程）",
     "An independent body will supervise the whole process.", 2),
    ("monitor", "v./n.", "监测、监控（monitor air quality 监测空气质量）",
     "Sensors monitor air quality in every district of the city.", 1),
    ("council", "n.", "委员会、市政会（the city council 市议会）",
     "The city council voted to build a new library.", 2),
    ("subsidy", "n.", "补贴、补助金（government subsidies 政府补贴）",
     "Government subsidies helped farmers buy better equipment last year.", 2),
    ("tax", "n./v.", "税；征税（raise taxes 增税）",
     "The government promised not to raise taxes this year.", 1),
    ("fund", "n./v.", "资金；资助（public funds 公共资金）",
     "The project depends on funds from local companies.", 1),
    ("allocate", "v.", "分配、拨给（allocate resources 分配资源）",
     "The school will allocate more money to rural campuses.", 2),
    ("healthcare", "n.", "医疗保健（public healthcare 公共医疗）",
     "Good public healthcare is expensive but worth it.", 1),
    ("housing", "n.", "住房（housing prices 房价）",
     "Rising housing prices push young families out of the city.", 1),
    ("property", "n.", "财产、房产（private property 私有财产）",
     "Owning property in big cities has become very difficult.", 1),
    ("resident", "n.", "居民（local residents 当地居民）",
     "Local residents complained about noise from the new station.", 1),
    ("urbanization", "n.", "城市化（rapid urbanization 快速城市化）",
     "Rapid urbanization has changed the way people live.", 2),
    ("congestion", "n.", "拥堵（traffic congestion 交通拥堵）",
     "Traffic congestion is worst during the morning rush hour.", 2),
    ("vehicle", "n.", "车辆（electric vehicles 电动汽车）",
     "Electric vehicles pay no parking fee in this city.", 1),
    ("penalty", "n.", "处罚、罚款（a heavy penalty 重罚）",
     "Drivers face a heavy penalty for using a phone.", 2),
    ("violate", "v.", "违反、侵犯（violate the rules 违反规定）",
     "Anyone who violates these rules will be fined.", 2),
    ("elderly", "n./adj.", "老年人；年长的（the elderly 老年群体）",
     "The city offers free bus rides for the elderly.", 1),
    ("insurance", "n.", "保险（health insurance 医疗保险）",
     "Health insurance covers most of the cost here.", 1),
    ("survey", "n./v.", "调查（conduct a survey 开展调查）",
     "A national survey found three common concerns among citizens.", 1),
    ("comply with", "phr.", "遵守、服从（comply with the rules 遵守规定）",
     "All factories must comply with the new waste rules.", 2),
    ("take effect", "phr.", "生效（take effect next month 下月生效）",
     "The new parking rules will take effect next week.", 1),
    ("in response to", "phr.", "回应、作为对……的回应（in response to the report 回应报告）",
     "The city acted in response to repeated complaints from parents.", 2),
])

# ---------------- argue 27 ----------------
add("argue", [
    ("demonstrate", "v.", "证明、演示（demonstrate the point 证明观点）",
     "The experiment demonstrates that enough sleep clearly improves memory.", 1),
    ("reveal", "v.", "揭示、表明（reveal the truth 揭示真相）",
     "The survey revealed that most parents worry about screens.", 1),
    ("illustrate", "v.", "说明、阐明（illustrate with an example 举例说明）",
     "This chart illustrates how quickly prices have risen.", 1),
    ("maintain", "v.", "主张、坚持认为（maintain that 坚持认为）",
     "Some economists maintain that the tax is too high.", 1),
    ("advocate", "v./n.", "主张、提倡；拥护者（advocate change 提倡变革）",
     "Many doctors advocate walking instead of driving to work.", 2),
    ("oppose", "v.", "反对（oppose the plan 反对该计划）",
     "Local farmers oppose building the factory near the river.", 1),
    ("justify", "v.", "证明……正当（justify the decision 为决定辩护）",
     "It is hard to justify spending so much on one party.", 2),
    ("contradict", "v.", "与……矛盾、反驳（contradict each other 互相矛盾）",
     "The two reports contradict each other on key details.", 2),
    ("hypothesis", "n.", "假设、假说（test a hypothesis 验证假设）",
     "The team tested their hypothesis with three separate studies.", 2),
    ("theory", "n.", "理论（in theory 理论上）",
     "In theory the plan works, but the cost is huge.", 1),
    ("notion", "n.", "观念、想法（the notion that 认为……的观念）",
     "The notion that money brings happiness is often questioned.", 2),
    ("concept", "n.", "概念（a basic concept 基本概念）",
     "The concept of lifelong learning is now widely accepted.", 1),
    ("interpret", "v.", "理解、解释（interpret the data 解读数据）",
     "Different readers interpret the ending in opposite ways.", 2),
    ("analyze", "v.", "分析（analyze the data 分析数据）",
     "Researchers analyzed ten years of health records carefully.", 1),
    ("examine", "v.", "审视、检查（examine the evidence 审视证据）",
     "The report examines why so many students drop out.", 1),
    ("finding", "n.", "研究结果、发现（key findings 主要发现）",
     "One key finding is that early help prevents later problems.", 1),
    ("sample", "n.", "样本（a small sample 小样本）",
     "The sample was too small to support any firm conclusion.", 1),
    ("perspective", "n.", "视角、观点（from a different perspective 从不同视角）",
     "Try to see the problem from a different perspective.", 1),
    ("argument", "n.", "论点、争论（a strong argument 有力的论点）",
     "Her strongest argument is that the plan saves money.", 1),
    ("limitation", "n.", "局限性、限制（a major limitation 主要局限）",
     "The study's main limitation is its short time frame.", 1),
    ("give rise to", "phr.", "引起、导致（give rise to concern 引起担忧）",
     "Cheap flights gave rise to a huge tourism industry.", 1),
    ("stem from", "phr.", "源于、由……造成（stem from poverty 源于贫困）",
     "Many of these health problems stem from poor housing.", 1),
    ("take ... into account", "phr.", "把……考虑在内（take costs into account 考虑成本）",
     "Good planners take local opinions into account first.", 1),
    ("shed light on", "phr.", "阐明、使……清楚（shed light on the issue 阐明问题）",
     "The new data may shed light on the mystery.", 2),
    ("on the contrary", "phr.", "相反、反之（on the contrary 恰恰相反，用于对比）",
     "The plan did not fail; on the contrary, it worked.", 1),
    ("in other words", "phr.", "换言之、换句话说（in other words 换言之，用于解释）",
     "In other words, the policy helps the rich most.", 1),
    ("to sum up", "phr.", "总之、概括地说（to sum up 总之，用于结论段）",
     "To sum up, the benefits clearly outweigh the risks.", 1),
])

# ---------------- data 26 ----------------
add("data", [
    ("proportion", "n.", "比例、部分（a large proportion of 很大比例的）",
     "A large proportion of graduates now work in service industries.", 1),
    ("ratio", "n.", "比率、比例（the ratio of A to B A 与 B 之比）",
     "The ratio of teachers to students has improved slightly.", 2),
    ("rate", "n.", "比率、速度（the birth rate 出生率）",
     "The unemployment rate fell to its lowest level since 2019.", 1),
    ("figure", "n.", "数字、数据（official figures 官方数据）",
     "Official figures show a steady drop in road accidents.", 1),
    ("statistics", "n.", "统计数据（recent statistics 最新统计数据）",
     "Recent statistics suggest that reading time keeps falling.", 1),
    ("poll", "n.", "民意调查（a recent poll 最近一次民调）",
     "A recent poll found strong support for the ban.", 2),
    ("graph", "n.", "图表、曲线图（the graph shows 图表显示）",
     "The graph shows how quickly the population is aging.", 1),
    ("chart", "n.", "图表（a bar chart 柱状图）",
     "The bar chart compares spending in five major cities.", 1),
    ("diagram", "n.", "示意图、图解（see the diagram 见图）",
     "The diagram explains how the new system works.", 2),
    ("peak", "n./v.", "峰值、达到高峰（peak at 达到峰值）",
     "Sales peaked in December and then fell sharply.", 1),
    ("fluctuate", "v.", "波动（fluctuate widely 大幅波动）",
     "Prices fluctuate widely from one season to the next.", 1),
    ("surge", "n./v.", "激增、涌起（a surge in demand 需求激增）",
     "There was a surge in demand for online courses.", 2),
    ("soar", "v.", "猛增、飙升（prices soar 价格飙升）",
     "Housing costs have soared in most big cities.", 2),
    ("plunge", "v.", "骤降、暴跌（plunge sharply 急剧下跌）",
     "Tourist numbers plunged after the storm hit the coast.", 2),
    ("dip", "v./n.", "小幅下降（a slight dip 小幅下滑）",
     "There was a slight dip in sales during the summer.", 2),
    ("climb", "v.", "攀升（climb steadily 稳步上升）",
     "Energy prices climbed steadily throughout the whole winter.", 1),
    ("steady", "adj.", "稳定的、稳步的（a steady rise 稳步上升）",
     "The report shows a steady rise in part-time work.", 1),
    ("gradual", "adj.", "逐渐的（a gradual decline 逐渐下降）",
     "The region saw a gradual decline in farm employment.", 1),
    ("rapid", "adj.", "快速的（rapid growth 快速增长）",
     "Rapid growth brought both new jobs and new problems.", 1),
    ("dramatic", "adj.", "急剧的、显著的（a dramatic increase 急剧增长）",
     "There has been a dramatic increase in online shopping.", 1),
    ("substantial", "adj.", "大量的、可观的（a substantial amount of 大量的）",
     "A substantial number of families now rent their homes.", 2),
    ("estimate", "v./n.", "估计、估算（it is estimated that 据估计）",
     "Experts estimate that half the waste can be recycled.", 1),
    ("exceed", "v.", "超过（exceed expectations 超出预期）",
     "Demand for the course exceeded all our expectations.", 1),
    ("respectively", "adv.", "分别地、各自地（A and B respectively 分别为 A 和 B）",
     "The two cities grew by six and nine percent respectively.", 1),
    ("on the rise", "phr.", "在上升、呈上升趋势（be on the rise 呈上升趋势）",
     "Online learning is clearly on the rise among adults.", 1),
    ("level off", "phr.", "趋于平稳（level off at 稳定在）",
     "Costs should level off once the new factory opens.", 2),
])

# ---------------- verb 26 ----------------
add("verb", [
    ("achieve", "v.", "实现、达到（achieve a goal 实现目标）",
     "She achieved her goal of studying abroad last year.", 1),
    ("accomplish", "v.", "完成、实现（accomplish a task 完成一项任务）",
     "We accomplished more in one week than expected.", 2),
    ("obtain", "v.", "获得、取得（obtain permission 获得许可）",
     "You must obtain permission before using these photos.", 1),
    ("acquire", "v.", "获得、习得（acquire skills 习得技能）",
     "Young children acquire language faster than most adults do.", 1),
    ("ensure", "v.", "确保、保证（ensure safety 确保安全）",
     "Please ensure that all windows are closed before leaving.", 1),
    ("guarantee", "v./n.", "保证、担保（guarantee quality 保证质量）",
     "The company guarantees a reply within two working days.", 1),
    ("undertake", "v.", "承担、着手（undertake a project 承担项目）",
     "The team undertook a survey of five hundred families.", 2),
    ("adopt", "v.", "采取、收养（adopt a policy 采取政策）",
     "Many schools have adopted a stricter phone policy.", 1),
    ("adapt", "v.", "适应、改编（adapt to change 适应变化）",
     "Older workers often find it hard to adapt.", 1),
    ("adjust", "v.", "调整、适应（adjust to 适应）",
     "It took me a month to adjust to night shifts.", 2),
    ("modify", "v.", "修改、调整（modify the plan 修改计划）",
     "We modified the design after the first test failed.", 2),
    ("establish", "v.", "建立、确立（establish a system 建立制度）",
     "The university established a research centre in 2015.", 1),
    ("promote", "v.", "促进、推广（promote growth 促进增长）",
     "The campaign promotes healthy eating among primary pupils.", 1),
    ("enhance", "v.", "提升、增强（enhance confidence 增强信心）",
     "Regular training can enhance staff confidence and skills.", 2),
    ("boost", "v./n.", "促进、提升（boost the economy 提振经济）",
     "Lower prices boosted sales during the holiday season.", 1),
    ("eliminate", "v.", "消除、淘汰（eliminate waste 消除浪费）",
     "The new system eliminated most of the paperwork.", 1),
    ("restrict", "v.", "限制（restrict access to 限制进入）",
     "Some cities restrict car use on smoggy days.", 1),
    ("tackle", "v.", "应对、处理（tackle a problem 处理问题）",
     "The city is trying to tackle youth unemployment.", 1),
    ("overcome", "v.", "克服（overcome difficulties 克服困难）",
     "He overcame his fear of speaking in public.", 1),
    ("pursue", "v.", "追求、从事（pursue a career 从事一份职业）",
     "She decided to pursue a career in medicine.", 1),
    ("identify", "v.", "识别、确认（identify the cause 找出原因）",
     "Doctors struggled to identify the cause of the pain.", 1),
    ("involve", "v.", "涉及、需要（involve doing 需要做）",
     "The job involves traveling to different cities monthly.", 1),
    ("play a role in", "phr.", "在……中起作用（play a key role in 起关键作用）",
     "Parents play a key role in shaping eating habits.", 1),
    ("take advantage of", "phr.", "利用（take advantage of the chance 利用机会）",
     "Students should take advantage of free campus facilities.", 1),
    ("be exposed to", "phr.", "接触、暴露于（be exposed to noise 暴露在噪音中）",
     "Children who are exposed to books read better later.", 1),
    ("be likely to", "phr.", "可能、有……倾向（be likely to do 可能做）",
     "Younger workers are more likely to change jobs often.", 1),
])


# ---------------- 难度校准：把进阶词降到 l=2，使 l=1 约占 40% ----------------
DEMOTE = {
    # tech
    "update", "browse", "portable", "compatible",
    # edu
    "attendance", "draft", "outline", "translate", "literature", "laboratory", "experiment",
    # env
    "sea level", "chemical", "natural resources", "wildlife", "nuclear",
    # health
    "outbreak", "epidemic", "pandemic", "calorie", "fitness",
    # work
    "occupation", "workplace", "overtime", "teamwork", "client", "manufacture",
    # culture
    "mainstream", "prejudice",
    # media
    "press", "follower", "release", "announce",
    # emo
    "delighted", "comfort", "sincere", "bond", "overwhelm",
    # gov
    "tax", "fund", "housing", "property", "vehicle",
    # argue
    "maintain", "concept", "sample", "argument", "on the contrary", "in other words",
    # data
    "statistics", "fluctuate", "gradual", "dramatic", "respectively",
    # verb
    "acquire", "guarantee", "boost", "restrict", "pursue", "identify", "involve",
}
for _x in R:
    if _x["w"] in DEMOTE:
        _x["l"] = 2

# ---------------- 校验 ----------------
IRREG = {
    "came": "come", "laid": "lay", "gave": "give", "given": "give",
    "undertook": "undertake", "overcame": "overcome", "denied": "deny",
    "took": "take", "taken": "take", "made": "make", "rose": "rise",
    "fell": "fall", "grew": "grow", "led": "lead", "built": "build",
    "kept": "keep", "brought": "bring", "held": "hold", "found": "find",
    "spent": "spend", "paid": "pay", "lost": "lose", "won": "win",
    "said": "say", "told": "tell", "thought": "think", "felt": "feel",
    "saw": "see", "seen": "see", "wrote": "write", "written": "write",
    "began": "begin", "begun": "begin", "chose": "choose", "drove": "drive",
}


def lemma(w):
    w = w.strip().lower().strip("-")
    if w in IRREG:
        return IRREG[w]
    if len(w) > 4 and w.endswith("ies"):
        return w[:-3] + "y"
    if len(w) > 4 and w.endswith("ied"):
        return w[:-3] + "y"
    if len(w) > 5 and w.endswith("ing"):
        return w[:-3]
    if len(w) > 4 and w.endswith("ed"):
        return w[:-2]
    if len(w) > 4 and w.endswith("es"):
        return w[:-2]
    if len(w) > 3 and w.endswith("s") and not w.endswith("ss"):
        return w[:-1]
    return w


def norm(s):
    return s.strip().lower()


def tokens(w):
    stop = {"be", "a", "an", "the", "to", "of", "in", "on", "with", "into", "for",
            "out", "up", "off", "at", "and", "by", "sb", "sth"}
    parts = [p for p in re.split(r"[^a-z\-]+", norm(w)) if p]
    return [p for p in parts if p not in stop]


def contains(e, w):
    sent = norm(e)
    if norm(w) in sent:
        return True
    toks = [lemma(t) for t in tokens(w)]
    if not toks:
        return False
    lemmas = {lemma(sw) for sw in re.findall(r"[a-z\-]+", sent)}
    for t in toks:
        if t in lemmas:
            continue
        if any(lw.startswith(t) or t.startswith(lw) for lw in lemmas if len(lw) >= 4 and len(t) >= 4):
            continue
        return False
    return True


with open(SEEDS, encoding="utf-8") as f:
    seeds = json.load(f)
seed_set = {norm(x["w"]) for x in seeds["words"]}

os.makedirs(os.path.dirname(OUT), exist_ok=True)
with open(OUT, "w", encoding="utf-8", newline="\n") as f:
    json.dump(R, f, ensure_ascii=False, indent=1)
    f.write("\n")

# 重新用 json.load 读回校验
with open(OUT, encoding="utf-8") as f:
    data = json.load(f)

errs = []
if len(data) != 320:
    errs.append(f"length={len(data)}")

ws = [norm(x["w"]) for x in data]
dups = {w for w in ws if ws.count(w) > 1}
if dups:
    errs.append(f"dup_in_file={sorted(dups)}")
inter = sorted(set(ws) & seed_set)
if inter:
    errs.append(f"seed_overlap={inter}")

PL = re.compile(r"^(n\.|v\.|adj\.|adv\.|prep\.|phr\.)(/(n\.|v\.|adj\.|adv\.|prep\.|phr\.))*$")
TOPICS = {"tech", "edu", "env", "health", "work", "culture", "media", "emo", "gov", "argue", "data", "verb"}
for i, x in enumerate(data):
    if set(x) != {"w", "p", "z", "e", "t", "l"}:
        errs.append(f"[{i}] fields={sorted(x)}")
        continue
    if not (isinstance(x["w"], str) and x["w"].strip() and x["w"] == x["w"].strip()):
        errs.append(f"[{i}] w={x['w']!r}")
    if not (isinstance(x["w"], str) and x["w"][0].islower()):
        errs.append(f"[{i}] w not lowercase: {x['w']!r}")
    if not (isinstance(x["p"], str) and PL.match(x["p"])):
        errs.append(f"[{i}] p={x['p']!r}")
    if not (isinstance(x["z"], str) and len(x["z"]) >= 6 and "（" in x["z"]):
        errs.append(f"[{i}] z={x['z']!r}")
    if not isinstance(x["t"], str) or x["t"] not in TOPICS:
        errs.append(f"[{i}] t={x['t']!r}")
    if not isinstance(x["l"], int) or isinstance(x["l"], bool) or x["l"] not in (1, 2):
        errs.append(f"[{i}] l={x['l']!r}")
    e = x["e"]
    if not isinstance(e, str) or not e or e[-1] not in ".?!":
        errs.append(f"[{i}] e no end punct: {e!r}")
    if re.search(r"[\u4e00-\u9fff]", e) or "[" in e or "]" in e:
        errs.append(f"[{i}] e bad chars: {e!r}")
    n = len(e.split())
    if not (8 <= n <= 14):
        errs.append(f"[{i}] e words={n}: {e!r}")
    if not contains(e, x["w"]):
        errs.append(f"[{i}] e missing '{x['w']}': {e!r}")

# 主题分布 / 比例
from collections import Counter
cnt = Counter(x["t"] for x in data)
for t, c in cnt.items():
    if not (22 <= c <= 32):
        errs.append(f"topic {t} count={c}")
if set(cnt) != TOPICS:
    errs.append(f"missing topics: {TOPICS - set(cnt)}")
phr = sum(1 for x in data if "phr." in x["p"])
if phr < 40:
    errs.append(f"phrases={phr} < 40")
l1 = sum(1 for x in data if x["l"] == 1)
ratio = l1 / len(data)

# 同主题同根词不超过 3
def root(w):
    return re.sub(r"(ing|ed|ment|ness|tion|sion|er|or|ive|al|ly|s)$", "", norm(w))
for t in TOPICS:
    rs = Counter(root(x["w"]) for x in data if x["t"] == t)
    bad = {k: v for k, v in rs.items() if v > 3}
    if bad:
        errs.append(f"root stack {t}: {bad}")

# 抽查 20 条
step = max(1, len(data) // 20)
sample = data[::step][:20]
ok_s = sum(1 for x in sample if contains(x["e"], x["w"]))

print("total:", len(data))
print("topics:", dict(sorted(cnt.items(), key=lambda kv: -kv[1])))
print("phrases:", phr, "| level1:", l1, f"({ratio:.1%})", "| level2:", len(data) - l1)
print("sample20 contain word:", f"{ok_s}/20")
print("errors:", len(errs))
for e_ in errs[:80]:
    print("  -", e_)
sys.exit(1 if errs else 0)