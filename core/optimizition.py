from ortools.sat.python import cp_model
import json

def run_optimization(people_dir):
    #==========初始化==========
    model=cp_model.CpModel()
    rooms=[]
    for i in range(2):
        rooms.append(f'trade_rooms_{i}')
    for i in range(2):
        rooms.append(f'manufacture_gold_{i}')
    for i in range(2):
        rooms.append(f'manufacture_exp_{i}')
    for i in range(3):
        rooms.append(f'electric_room_{i}')
    rooms.append('dorm_room')#容量20的空房间（模拟宿舍/挂件干员位置）
    TradeRoomNum=0
    for room in rooms:
        if 'trade' in room:
            TradeRoomNum+=1
    GoldRoomNum=0
    for room in rooms:
        if 'gold' in room:
            GoldRoomNum+=1
    ExpRoomNum=0
    for room in rooms:
        if 'exp' in room:
            ExpRoomNum+=1
    ElectricRoomNum=0
    for room in rooms:
        if 'electric' in room:
            ElectricRoomNum+=1
    #所有干员
    for op in people_dir.keys():
        if people_dir[op]['owned']==False and people_dir[op]['elite']==True:
            print(f'{op}数据错误，该干员未拥有但已精英化')
    people=people_dir.keys()
    owned_people=[]
    elited_people=[]
    for op in people_dir.keys():
        if people_dir[op]['owned']==True:
            owned_people.append(op)
    for op in people_dir.keys():
        if people_dir[op]['elite']==True:
            elited_people.append(op)
    #特殊团体
    Shade_Country_Hunting_Team_ops=['VioletMizutsuneOrchid','ZinogreSCatapult','RhodesIslandRecon']#泡影国狩猎小队
    Laterano_ops=['Plume','Adnachiel','Executor','Mostima','Ambriel','Arena','Archetto','Fiameetta','Enforcer','Spuria',
                  'Insider','Virtuosa','Lemuen','SanktaMiksaparato','Confess47']
    Exusiai_ops=['Exusiai','ExusiaiTheNewCovenant']
    BSSafe_ops=['Almond','Franka','Liskarm','Jassica','Vanilla','Surfer']
    Robot_ops=['Confess47','GALLUS2','Lancet2','THRMEX','Castle3','Friston3','JusticeKnight','PhonoR0']
    RhineLab_ops=['Silence','Ifrit','Saria','Ptilopsis','Mayer','Magallan','Dorothy','Astgenne','Muelsyse','Nasti']
    C_more_than_16_ops={}
    A1_team_ops=['Hibiscus','Lava','Beagle','Fang','Kroos']
    Ursus_students_ops=['Poca','Zima','Истина','Gumi','Лето','Absinthe']
    Glasgow_ops=['Siege','Morgan','Dagda','Indra']
    SEES_ops=['MakotoYuki','Aegis']#S.E.E.S.（岳羽由加莉、虎狼丸未在技能表收录）
    Elite_ops=['Rosmontis','Blaze','BlazeTheIgnitingSpark','Mantra','Mechanist']#精英干员（逻各斯、电弧未在技能表收录）
    Sui_ops=['Shu']#岁（年、夕、令、重岳、余、望未在技能表收录）
    Durin_ops=['Minimalist','Myrcle','Chestnut']#杜林族（杜林、特克诺未在技能表收录）
    #干员的解
    X={}
    for op in owned_people:
        X[op]={}
        for room in rooms:
            X[op][room]=model.NewBoolVar(f'{op}_in_{room}')
    #定义函数
    def get_var(op,room):
        if op in X:
            return X[op][room]
        else:
            return 0
    def op_has_skill(dir,op):#字典中记录着技能的三种形式：0表示只有未精英化有，1表示只有精英化有，2表示无论是否精英化都有
        if dir[op]==2 and people_dir[op]['owned']==True:
            return 1
        elif dir[op]==1 and people_dir[op]['elite']==True:
            return 1
        elif dir[op]==0 and people_dir[op]['owned']==True and people_dir[op]['elite']==False:
            return 1
        else:
            return 0
    #房间效率
    E={}
    for room in rooms:
        if 'dorm' in room:
            E[room]=0
        else:
            E[room]=100
    #房间容量
    C={}
    for room in rooms:
        if 'trade' in room:
            C[room]=10
        if 'manufacture' in room:
            C[room]=54
        if 'electric' in room or 'dorm' in room:
            C[room]=0

    #==========约束方程==========
    ###全局约束###
    for person in owned_people:
        model.AddAtMostOne(X[person][room] for room in rooms)
    for room in rooms:
        if 'electric' in room:
            model.Add(sum(X[person][room] for person in owned_people)<=1)
        elif 'dorm' in room:
            model.Add(sum(X[person][room] for person in owned_people)<=20)
        else:
            model.Add(sum(X[person][room] for person in owned_people)<=3)

    ###技能约束###
    ##数值加成技能
    #物流专家：能天使（精二）
    if people_dir['Exusiai']['elite']==True:
        for room in rooms:
            if 'trade' in room:
                E[room]+=35*X['Exusiai'][room]
    #醉翁之意αβ：拉普兰德
    if people_dir['Lappland']['elite']==True:
        if people_dir['Texas']['owned']==True:
            for room in rooms:
                if 'trade' in room:
                    Z_ZuiWengZhiYi=model.NewBoolVar(f'Z_ZuiWengZhiYi_{room}')
                    model.AddMultiplicationEquality(Z_ZuiWengZhiYi,[X['Texas'][room],X['Lappland'][room]])
                    C[room]+=4*Z_ZuiWengZhiYi
    elif people_dir['Lappland']['owned']==True:
        if people_dir['Texas']['owned'] == True:
            for room in rooms:
                if 'trade' in room:
                    Z_ZuiWengZhiYi=model.NewBoolVar(f'Z_ZuiWengZhiYi_{room}')
                    model.AddMultiplicationEquality(Z_ZuiWengZhiYi,[X['Texas'][room],X['Lappland'][room]])
                    C[room]+=2*Z_ZuiWengZhiYi
    #恩怨：德克萨斯
    if people_dir['Texas']['owned']==True:
        if people_dir['Lappland']['owned']==True:
            for room in rooms:
                if 'trade' in room:
                    Z_EnYuan=model.NewBoolVar(f'Z_EnYuan_{room}')
                    model.AddMultiplicationEquality(Z_EnYuan,[X['Texas'][room],X['Lappland'][room]])
                    E[room]+=65*Z_EnYuan
    #默契（心情技能）：德克萨斯
    #交际：古米、月见夜、空爆
    JiaoJi_ops={'Gumi':2,'Midnight':2,'Catapult':2}
    for room in rooms:
        if 'trade' in room:
            for op in JiaoJi_ops.keys():
                if op_has_skill(JiaoJi_ops,op):
                    E[room]+=30*X[op][room]
    #订单分发α：蛇屠箱、衡沙、风絮、深海色、安德切尔、香草、海蒂、琳琅诗怀雅、真言、蕾缪安
    DingDanFenFa_Alpha_ops={'Cuora':1,'SandReckoner':0,'Taraxacum':2,'Deepcolor':2,'Adnachiel':2,'Vanilla':1,'Heidi':0,
                            'SwireTheElegantWit':2,'Mantra':0,'Lemuen':0}
    for room in rooms:
        if 'trade' in room:
            for op in DingDanFenFa_Alpha_ops.keys():
                if op_has_skill(DingDanFenFa_Alpha_ops,op):
                    E[room]+=20*X[op][room]
    #订单分发β：慕斯、夜刀、夜烟、安比尔、瑰盐、缠丸、芬
    DingDanFenFa_Beta_ops={'Mousse':2,'Yato':2,'Haze':1,'Ambriel':1,'Matoimaru':1,'Fang':1,'RoseSalt':1}
    for room in rooms:
        if 'trade' in room:
            for op in DingDanFenFa_Beta_ops.keys():
                if op_has_skill(DingDanFenFa_Beta_ops,op):
                    E[room]+=30*X[op][room]
    #订单管理α：黑角、翎羽、四月
    DingDanGuanLi_Alpha_ops={'NoirCorne':1,'Plume':1,'April':0}
    for room in rooms:
        if 'trade' in room:
            for op in DingDanGuanLi_Alpha_ops:
                if op_has_skill(DingDanGuanLi_Alpha_ops,op):
                    E[room]+=10*X[op][room]
                    C[room]+=2*X[op][room]
    #对陆接洽代表αβ：深巡
    Ulpianus_working_Int=0
    Ulpianus_working=model.NewBoolVar('Ulpianus_working')
    for room in rooms:
        Ulpianus_working_Int+=get_var('Ulpianus',room)
    model.Add(Ulpianus_working==Ulpianus_working_Int)
    if people_dir['Underflow']['owned']==True and people_dir['Underflow']['elite']==False:
        for room in rooms:
            if 'trade' in room:
                E[room]+=25*X['Underflow'][room]
                Z_Underflow_Ulpianus=model.NewBoolVar(f'Z_Underflow_Ulpianus_{room}')
                model.AddMultiplicationEquality(Z_Underflow_Ulpianus,[X['Underflow'][room],Ulpianus_working])
                E[room]+=5*Z_Underflow_Ulpianus
    elif people_dir['Underflow']['elite']==True:
        for room in rooms:
            if 'trade' in room:
                E[room]+=30*X['Underflow'][room]
                Z_Underflow_Ulpianus=model.NewBoolVar(f'Z_Underflow_Ulpianus_{room}')
                model.AddMultiplicationEquality(Z_Underflow_Ulpianus,[X['Underflow'][room],Ulpianus_working])
                E[room]+=10*Z_Underflow_Ulpianus
    #勤俭经营αβ：吉星
    if people_dir['Kichisei']['owned']==True and people_dir['Kichisei']['elite']==False:
        for room in rooms:
            if 'trade' in room:
                total_ops_in_room=sum(X[op][room] for op in owned_people)#计算当前房间内的总干员数
                Z_Kichisei_bonus=model.NewIntVar(0,40,f'Z_Kichisei_bonus_{room}')
                model.Add(Z_Kichisei_bonus==10*(total_ops_in_room-1)).OnlyEnforceIf(X['Kichisei'][room])
                model.Add(Z_Kichisei_bonus==0).OnlyEnforceIf(X['Kichisei'][room].Not())
                E[room]+=Z_Kichisei_bonus
    elif people_dir['Kichisei']['elite']==True:
        for room in rooms:
            if 'trade' in room:
                total_ops_in_room=sum(X[op][room] for op in owned_people)  #计算当前房间内的总干员数
                Z_Kichisei_bonus=model.NewIntVar(0,40,f'Z_Kichisei_bonus_{room}')
                model.Add(Z_Kichisei_bonus==20*(total_ops_in_room-1)).OnlyEnforceIf(X['Kichisei'][room])
                model.Add(Z_Kichisei_bonus==0).OnlyEnforceIf(X['Kichisei'][room].Not())
                E[room]+=Z_Kichisei_bonus
    #供应管理：玫兰莎、梓兰、远山
    GongYingGuanLi_ops={'Melantha':2,'Orchid':1,'Gitano':2}
    for room in rooms:
        if 'trade' in room:
            for op in GongYingGuanLi_ops:
                if op_has_skill(GongYingGuanLi_ops,op):
                    E[room]+=25*X[op][room]
                    C[room]+=1*X[op][room]
    #企鹅物流α：可颂（精0）、能天使（精零）
    QiEWuLiu_Alpha_ops={'Croissant':0,'Exusiai':0}
    for room in rooms:
        if 'trade' in room:
            for op in QiEWuLiu_Alpha_ops:
                if op_has_skill(QiEWuLiu_Alpha_ops,op):
                    E[room]+=20*X[op][room]
    #喀兰贸易α：角峰、讯使
    KaLanMaoYi_Alpha_ops={'Matterhorn':2,'Courier':2,'SilverAsh':0}
    for room in rooms:
        if 'trade' in room:
            for op in KaLanMaoYi_Alpha_ops:
                if op_has_skill(KaLanMaoYi_Alpha_ops,op):
                    E[room]+=15*X[op][room]
                    C[room]+=2*X[op][room]
    #钱不我待：瑰盐
    if people_dir['RoseSalt']['owned']==True:
        for room in rooms:
            if 'trade' in room:
                C[room]+=1*X['RoseSalt'][room]
    #急性子：芬
    #等价效率24.375，求解器只支持整数因此取24
    if people_dir['Fang']['owned']==True:
        for room in rooms:
            if 'manufacture' in room:
                E[room]+=24*X['Fang'][room]
    #慢性子：克洛丝
    #等价效率22.9，求解器只支持整数因此取23
    if people_dir['Kroos']['owned']==True:
        for room in rooms:
            if 'manufacture' in room:
                E[room]+=23*X['Kroos'][room]
    #队长的自觉：焰狐龙梓兰
    if people_dir['VioletMizutsuneOrchid']['elite']==True:
        Shade_Country_Hunting_Team_num=0
        for r in rooms:
            if 'trade' in r:
                for op in Shade_Country_Hunting_Team_ops:
                    Shade_Country_Hunting_Team_num+=get_var(op,r)
        for room in rooms:
            if 'trade' in room:
                Z_Shade_Country_Hunting_Team_bonus=model.NewIntVar(0,60,f'Z_Shade_Country_Hunting_Team_bonus_{room}')
                model.Add(Z_Shade_Country_Hunting_Team_bonus==Shade_Country_Hunting_Team_num*20).OnlyEnforceIf(X['VioletMizutsuneOrchid'][room])
                model.Add(Z_Shade_Country_Hunting_Team_bonus==0).OnlyEnforceIf(X['VioletMizutsuneOrchid'][room].Not())
                C[room]+=3*X['VioletMizutsuneOrchid'][room]
                E[room]+=Z_Shade_Country_Hunting_Team_bonus
    #谈判：桃金娘、暗索、史都华德
    TanPan_ops={'Myrcle':2,'Rope':1,'Steward':2}
    for room in rooms:
        if 'trade' in room:
            for op in TanPan_ops:
                if op_has_skill(TanPan_ops,op):
                    C[room]+=5*X[op][room]
    #同城加急单：新约能天使
    if people_dir['ExusiaiTheNewCovenant']['elite']==True:
        for room in rooms:
            if 'trade' in room:
                Laterano_count=0
                for op in Laterano_ops:
                    Laterano_count+=get_var(op,room)
                Z_TongChengJiaJiDan_bonus=model.NewIntVar(0,45,f'Z_TongChengJiaJiDan_bonus_{room}')
                model.Add(Z_TongChengJiaJiDan_bonus==15*Laterano_count).OnlyEnforceIf(X['ExusiaiTheNewCovenant'][room])
                model.Add(Z_TongChengJiaJiDan_bonus==0).OnlyEnforceIf(X['ExusiaiTheNewCovenant'][room].Not())
                E[room]+=Z_TongChengJiaJiDan_bonus
    #相伴：蕾缪安
    if people_dir['Lemuen']['elite']==True:
        for room in rooms:
            if 'trade' in room:
                E[room]+=20*X['Lemuen'][room]
                Exusiai_count=[]
                for op in Exusiai_ops:
                    Exusiai_count.append(get_var(op,room))
                Has_Exusiai=model.NewBoolVar(f'Has_Exusiai_{room}')
                model.AddMaxEquality(Has_Exusiai,Exusiai_count)
                Z_Lemuan_Exusiai=model.NewBoolVar(f'Z_Lemuen_Exusiai_{room}')
                model.AddMultiplicationEquality(Z_Lemuan_Exusiai,[X['Lemuen'][room],Has_Exusiai])
                E[room]+=25*Z_Lemuan_Exusiai
    #家族经营α：贝洛内
    Vigil_is_working=model.NewBoolVar('Vigil_is_working')
    Vigil_working_expr=0
    for room in rooms:
        Vigil_working_expr+=get_var('Vigil',room)
    model.Add(Vigil_is_working==Vigil_working_expr)
    if people_dir['Bellone']['owned']==True and people_dir['Bellone']['elite']==False:
        for room in rooms:
            if 'trade' in room:
                E[room]+=25*X['Bellone'][room]
                Bellone_workingVigil=model.NewBoolVar(f'Bellone_workingVigil_{room}')
                model.AddMultiplicationEquality(Bellone_workingVigil,[X['Bellone'][room],Vigil_is_working])
                E[room]+=5*Bellone_workingVigil
    #家族经营β：贝洛内
    if people_dir['Bellone']['elite']==True:
        for room in rooms:
            if 'trade' in room:
                E[room]+=30*X['Bellone'][room]
                Bellone_workingVigil=model.NewBoolVar(f'Bellone_workingVigil_{room}')
                model.AddMultiplicationEquality(Bellone_workingVigil,[X['Bellone'][room],Vigil_is_working])
                E[room]+=10*Bellone_workingVigil
    #外贸决议α：维娜维多利亚
    if people_dir['VinaVictoria']['owned']==True and people_dir['VinaVictoria']['elite']==False:
        for room in rooms:
            if 'trade' in room:
                E[room]+=30*X['VinaVictoria'][room]
    #外贸决议β：维娜维多利亚
    if people_dir['VinaVictoria']['elite']==True:
        for room in rooms:
            if 'trade' in room:
                E[room]+=30*X['VinaVictoria'][room]
                Has_Glasgow=model.NewBoolVar(f'Has_Glasglow_{room}')
                WaiMaoJueYiBeta_bonus=model.NewIntVar(0,10,f'WaiMaoJueYiBeta_{room}')
                Glasgow_num=0
                for op in Glasgow_ops:
                    Glasgow_num+=get_var(op,room)
                model.Add(Glasgow_num>=1).OnlyEnforceIf(Has_Glasgow)
                model.Add(Glasgow_num==0).OnlyEnforceIf(Has_Glasgow.Not())
                model.AddMultiplicationEquality(WaiMaoJueYiBeta_bonus,[10*X['VinaVictoria'][room],Has_Glasgow])
                E[room]+=WaiMaoJueYiBeta_bonus
    #白手起家αβ：赫德雷
    Ines_or_W_num=0
    Ines_num=0
    for room in rooms:
        if 'trade' in room or 'manufacture' in room or 'electric' in room:
            Ines_or_W_num+=get_var('Ines',room)
            Ines_or_W_num+=get_var('W',room)
            Ines_num+=get_var('Ines',room)
    if people_dir['Hoederer']['owned']==True and people_dir['Hoederer']['elite']==False:
        for room in rooms:
            if 'trade' in room:
                E[room]+=25*X['Hoederer'][room]
                BaiShouQiJiaAlpha_bonus=model.NewIntVar(0,5,f'BaiShouQiJiaAlpha_bonus_{room}')
                model.Add(BaiShouQiJiaAlpha_bonus==5*Ines_num).OnlyEnforceIf(X['Hoederer'][room])
                E[room]+=BaiShouQiJiaAlpha_bonus
    if people_dir['Hoederer']['elite']==True:
        for room in rooms:
            if 'trade' in room:
                E[room]+=30*X['Hoederer'][room]
                BaiShouQiJiaBeta_bonus=model.NewIntVar(0,10,f'BaiShouQiJiaBeta_bonus_{room}')
                model.Add(BaiShouQiJiaBeta_bonus==5*Ines_or_W_num).OnlyEnforceIf(X['Hoederer'][room])
                E[room]+=BaiShouQiJiaBeta_bonus
    #未偿还的债务：贝洛内
    if people_dir['Bellone']['owned']==True:
        for room in rooms:
            if 'trade' in room:
                Bellone_Vigil=model.NewBoolVar(f'Bellone_Vigil_{room}')
                model.AddMultiplicationEquality(Bellone_Vigil,[X['Bellone'][room],get_var('Vigil',room)])
                C[room]+=2*Bellone_Vigil
    #跳过干员：孑（效率与换班频率高度相关）
    #订单管理β：四月（精二）、涤火杰西卡
    DingDanGuanLi_Beta_ops={'April':1,'JessicaTheLiberated':2}
    for room in rooms:
        if 'trade' in room:
            for op in DingDanGuanLi_Beta_ops:
                if op_has_skill(DingDanGuanLi_Beta_ops,op):
                    E[room]+=10*X[op][room]
                    C[room]+=4*X[op][room]
    #企鹅物流β：空
    QiEWuLiu_Beta_ops={'Sora':1}
    for room in rooms:
        if 'trade' in room:
            for op in QiEWuLiu_Beta_ops:
                if op_has_skill(QiEWuLiu_Beta_ops,op):
                    E[room]+=30*X[op][room]
    #使命必达：可颂
    if people_dir['Croissant']['elite']==True:
        for room in rooms:
            if 'trade' in room:
                E[room]+=30*X['Croissant'][room]
                C[room]+=1*X['Croissant'][room]
    #喀兰贸易β：崖心
    KaLanMaoYi_Beta_ops={'Cliffheart':1}
    for room in rooms:
        if 'trade' in room:
            for op in KaLanMaoYi_Beta_ops:
                if op_has_skill(KaLanMaoYi_Beta_ops,op):
                    E[room]+=15*X[op][room]
                    C[room]+=4*X[op][room]
    #喀兰之主：银灰
    if people_dir['SilverAsh']['elite']==True:
        for room in rooms:
            if 'trade' in room:
                E[room]+=20*X['SilverAsh'][room]
                C[room]+=4*X['SilverAsh'][room]
    #名流欢会：海蒂
    if people_dir['Heidi']['elite']==True:
        for room in rooms:
            if 'trade' in room:
                E[room]+=35*X['Heidi'][room]
    #大巴扎管理学：衡沙
    if people_dir['SandReckoner']['elite']==True:
        for room in rooms:
            if 'trade' in room:
                E[room]+=30*X['SandReckoner'][room]
                C[room]+=1*X['SandReckoner'][room]
    #精英小队：真言（逻各斯、电弧未在技能表收录）
    if people_dir['Mantra']['elite']==True:
        Elite_room_vars=[]
        for r in rooms:
            r_sum=sum(get_var(op,r) for op in Elite_ops)
            has_elite_op=model.NewBoolVar(f'Has_EliteOp_{r}')
            model.Add(r_sum>=1).OnlyEnforceIf(has_elite_op)
            model.Add(r_sum==0).OnlyEnforceIf(has_elite_op.Not())
            Elite_room_vars.append(has_elite_op)
        Elite_room_total=model.NewIntVar(0,10,'Elite_room_total')
        model.AddMinEquality(Elite_room_total,[sum(Elite_room_vars),10])
        for room in rooms:
            if 'trade' in room:
                E[room]+=25*X['Mantra'][room]
                JingYingXiaoDui_bonus=model.NewIntVar(0,20,f'JingYingXiaoDui_bonus_{room}')
                model.Add(JingYingXiaoDui_bonus==2*Elite_room_total).OnlyEnforceIf(X['Mantra'][room])
                model.Add(JingYingXiaoDui_bonus==0).OnlyEnforceIf(X['Mantra'][room].Not())
                E[room]+=JingYingXiaoDui_bonus
    #峯驰物流、少当家：拜松
    if people_dir['Bison']['owned']==True and people_dir['Bison']['elite']==False:
        for room in rooms:
            if 'trade' in room:
                E[room]+=20*X['Bison'][room]
    elif people_dir['Bison']['elite']==True:
        for room in rooms:
            if 'trade' in room:
                E[room]+=30*X['Bison'][room]
                C[room]+=1*X['Bison'][room]
    #半身人公会代表：齐尔查克（熟悉的味道需森西提供魔物料理，暂未建模）
    if people_dir['Chilchuck']['owned']==True:
        for room in rooms:
            if 'trade' in room:
                E[room]+=30*X['Chilchuck'][room]
                C[room]+=1*X['Chilchuck'][room]
    #气氛组：雷狼龙S空爆
    if people_dir['ZinogreSCatapult']['elite']==True:
        for room in rooms:
            if 'trade' in room:
                E[room]+=35*X['ZinogreSCatapult'][room]
    #新城贸易（视会客室等级为3级，共40%效率）：伺夜
    if people_dir['Vigil']['elite']==True:
        for room in rooms:
            if 'trade' in room:
                E[room]+=40*X['Vigil'][room]
    #天生的顾问（视会客室等级为3级，共30%效率）：渡桥
    if people_dir['Mitm']['elite']==True:
        for room in rooms:
            if 'trade' in room:
                E[room]+=30*X['Mitm'][room]
    #暖场（心情技能）：火哨
    #代为说项：火哨
    if people_dir['Firewhistle']['elite']==True:
        for room in rooms:
            if 'trade' in room:
                total_ops_in_room=sum(X[op][room] for op in owned_people)
                Z_DaiWeiShuoXiang_bonus=model.NewIntVar(0,30,f'Z_DaiWeiShuoXiang_bonus_{room}')
                model.Add(Z_DaiWeiShuoXiang_bonus==15*(total_ops_in_room-1)).OnlyEnforceIf(X['Firewhistle'][room])
                model.Add(Z_DaiWeiShuoXiang_bonus==0).OnlyEnforceIf(X['Firewhistle'][room].Not())
                E[room]+=Z_DaiWeiShuoXiang_bonus
    #帮派指南针：摩根
    if people_dir['Morgan']['elite']==True:
        for room in rooms:
            if 'trade' in room:
                Glasgow_trade_num=sum(get_var(op,room) for op in Glasgow_ops)
                BangPaiZhiNanZhen_bonus=model.NewIntVar(0,60,f'BangPaiZhiNanZhen_bonus_{room}')
                model.Add(BangPaiZhiNanZhen_bonus==20*Glasgow_trade_num).OnlyEnforceIf(X['Morgan'][room])
                model.Add(BangPaiZhiNanZhen_bonus==0).OnlyEnforceIf(X['Morgan'][room].Not())
                E[room]+=BangPaiZhiNanZhen_bonus
                Morgan_Siege=model.NewBoolVar(f'Morgan_Siege_{room}')
                model.AddMultiplicationEquality(Morgan_Siege,[X['Morgan'][room],get_var('Siege',room)])
                E[room]+=35*Morgan_Siege
    #虔诚筹款αβ（视宿舍为4间5级，共20级）：空弦
    if people_dir['Archetto']['owned']==True and people_dir['Archetto']['elite']==False:
        for room in rooms:
            if 'trade' in room:
                E[room]+=20*X['Archetto'][room]
    elif people_dir['Archetto']['elite']==True:
        for room in rooms:
            if 'trade' in room:
                E[room]+=40*X['Archetto'][room]
    #精准排期：石英
    if people_dir['Quartz']['elite']==True:
        recipe_types=(1 if GoldRoomNum>0 else 0)+(1 if ExpRoomNum>0 else 0)
        for room in rooms:
            if 'trade' in room:
                E[room]+=(30+2*recipe_types)*X['Quartz'][room]
    #“孺子可教！”：风絮（年、夕、令、重岳、余、望未在技能表收录）
    if people_dir['Taraxacum']['elite']==True:
        Sui_room_vars=[]
        for r in rooms:
            r_sum=sum(get_var(op,r) for op in Sui_ops)
            has_sui=model.NewBoolVar(f'Has_Sui_{r}')
            model.Add(r_sum>=1).OnlyEnforceIf(has_sui)
            model.Add(r_sum==0).OnlyEnforceIf(has_sui.Not())
            Sui_room_vars.append(has_sui)
        Sui_room_total=model.NewIntVar(0,5,'Sui_room_total')
        model.AddMinEquality(Sui_room_total,[sum(Sui_room_vars),5])
        for room in rooms:
            if 'trade' in room:
                RuZiKeJiao_bonus=model.NewIntVar(0,20,f'RuZiKeJiao_bonus_{room}')
                model.Add(RuZiKeJiao_bonus==4*Sui_room_total).OnlyEnforceIf(X['Taraxacum'][room])
                model.Add(RuZiKeJiao_bonus==0).OnlyEnforceIf(X['Taraxacum'][room].Not())
                E[room]+=RuZiKeJiao_bonus
    #可爱的艾露猫：泰拉大陆调查团（木天蓼由火龙S黑角、麒麟R夜刀提供，暂未建模）
    if people_dir['TerraResearchCommission']['owned']==True:
        for room in rooms:
            if 'trade' in room:
                E[room]+=5*X['TerraResearchCommission'][room]
                C[room]+=2*X['TerraResearchCommission'][room]
    #多面逢源（视贸易站为3级）：佩佩
    if people_dir['Pepe']['owned']==True:
        for room in rooms:
            if 'trade' in room:
                C[room]+=3*X['Pepe'][room]
    #跋山涉水、万里传书（心情技能）：铎铃
    #特别订单（效率+10%部分，订单收益倍率在独立乘区计算）：可露希尔
    if people_dir['Closure']['elite']==True:
        for room in rooms:
            if 'trade' in room:
                E[room]+=10*X['Closure'][room]
    #天真的谈判者（效率+10%部分，订单收益倍率在独立乘区计算）：U-Official
    if people_dir['UOfficial']['owned']==True:
        for room in rooms:
            if 'trade' in room:
                E[room]+=10*X['UOfficial'][room]
    #威压、不怒自威：锏
    if people_dir['Degenbrecher']['owned']==True and people_dir['Degenbrecher']['elite']==False:
        for room in rooms:
            if 'trade' in room:
                E[room]+=20*X['Degenbrecher'][room]
                C[room]-=2*X['Degenbrecher'][room]
    elif people_dir['Degenbrecher']['elite']==True:
        for room in rooms:
            if 'trade' in room:
                E[room]+=25*X['Degenbrecher'][room]
                C[room]-=6*X['Degenbrecher'][room]
    #赤金生产线体系（销路宣发、际崖居民、订单流可视化αβ、物流规划αβ）：鸿雪、绮良、图耶
    Durin_num=0
    for r in rooms:
        for op in Durin_ops:
            Durin_num+=get_var(op,r)
    Bounded_Durin_num=model.NewIntVar(0,4,'Bounded_Durin_num')
    model.AddMinEquality(Bounded_Durin_num,[Durin_num,4])
    for room in rooms:
        if 'trade' in room:
            Pozyomka_durin_lines=model.NewIntVar(0,4,f'Pozyomka_durin_lines_{room}')
            if people_dir['Позёмка']['elite']==True:
                model.Add(Pozyomka_durin_lines==Bounded_Durin_num).OnlyEnforceIf(X['Позёмка'][room])
                model.Add(Pozyomka_durin_lines==0).OnlyEnforceIf(X['Позёмка'][room].Not())
            else:
                model.Add(Pozyomka_durin_lines==0)
            Base_gold_lines=model.NewIntVar(0,20,f'Base_gold_lines_{room}')
            model.Add(Base_gold_lines==GoldRoomNum+Pozyomka_durin_lines)
            Kirara_extra_lines=model.NewIntVar(0,20,f'Kirara_extra_lines_{room}')
            if people_dir['Kirara']['owned']==True and people_dir['Kirara']['elite']==False:
                E[room]+=5*X['Kirara'][room]
                Kirara_q=model.NewIntVar(0,5,f'Kirara_q_{room}')
                model.AddDivisionEquality(Kirara_q,Base_gold_lines,4)
                model.Add(Kirara_extra_lines==2*Kirara_q).OnlyEnforceIf(X['Kirara'][room])
                model.Add(Kirara_extra_lines==0).OnlyEnforceIf(X['Kirara'][room].Not())
            elif people_dir['Kirara']['elite']==True:
                E[room]+=5*X['Kirara'][room]
                Kirara_q=model.NewIntVar(0,10,f'Kirara_q_{room}')
                model.AddDivisionEquality(Kirara_q,Base_gold_lines,2)
                model.Add(Kirara_extra_lines==2*Kirara_q).OnlyEnforceIf(X['Kirara'][room])
                model.Add(Kirara_extra_lines==0).OnlyEnforceIf(X['Kirara'][room].Not())
            else:
                model.Add(Kirara_extra_lines==0)
            Total_gold_lines=model.NewIntVar(0,40,f'Total_gold_lines_{room}')
            model.Add(Total_gold_lines==Base_gold_lines+Kirara_extra_lines)
            if people_dir['Позёмка']['owned']==True:
                Pozyomka_bonus=model.NewIntVar(0,200,f'Pozyomka_bonus_{room}')
                model.Add(Pozyomka_bonus==5*Total_gold_lines).OnlyEnforceIf(X['Позёмка'][room])
                model.Add(Pozyomka_bonus==0).OnlyEnforceIf(X['Позёмка'][room].Not())
                E[room]+=Pozyomka_bonus
            if people_dir['Tuye']['owned']==True and people_dir['Tuye']['elite']==False:
                E[room]+=5*X['Tuye'][room]
                Tuye_q=model.NewIntVar(0,10,f'Tuye_q_{room}')
                model.AddDivisionEquality(Tuye_q,Total_gold_lines,4)
                Tuye_bonus=model.NewIntVar(0,150,f'Tuye_bonus_{room}')
                model.Add(Tuye_bonus==15*Tuye_q).OnlyEnforceIf(X['Tuye'][room])
                model.Add(Tuye_bonus==0).OnlyEnforceIf(X['Tuye'][room].Not())
                E[room]+=Tuye_bonus
            elif people_dir['Tuye']['elite']==True:
                E[room]+=5*X['Tuye'][room]
                Tuye_q=model.NewIntVar(0,20,f'Tuye_q_{room}')
                model.AddDivisionEquality(Tuye_q,Total_gold_lines,2)
                Tuye_bonus=model.NewIntVar(0,300,f'Tuye_bonus_{room}')
                model.Add(Tuye_bonus==15*Tuye_q).OnlyEnforceIf(X['Tuye'][room])
                model.Add(Tuye_bonus==0).OnlyEnforceIf(X['Tuye'][room].Not())
                E[room]+=Tuye_bonus
    #宿舍人数、人间烟火与感知信息共享变量
    Dorm_ops_num=model.NewIntVar(0,20,'Dorm_ops_num')
    model.Add(Dorm_ops_num==sum(X[op]['dorm_room'] for op in owned_people))
    #人间烟火：乌有（夕、令、重岳、桑葚未在技能表收录）
    RenJianYanHuo=model.NewIntVar(0,20,'RenJianYanHuo')
    if people_dir['MrNothing']['elite']==True:
        MrNothing_in_trade=model.NewBoolVar('MrNothing_in_trade')
        model.Add(MrNothing_in_trade==sum(X['MrNothing'][r] for r in rooms if 'trade' in r))
        model.Add(RenJianYanHuo==Dorm_ops_num).OnlyEnforceIf(MrNothing_in_trade)
        model.Add(RenJianYanHuo==0).OnlyEnforceIf(MrNothing_in_trade.Not())
        for room in rooms:
            if 'trade' in room:
                MrNothing_bonus=model.NewIntVar(0,20,f'MrNothing_bonus_{room}')
                model.Add(MrNothing_bonus==RenJianYanHuo).OnlyEnforceIf(X['MrNothing'][room])
                model.Add(MrNothing_bonus==0).OnlyEnforceIf(X['MrNothing'][room].Not())
                E[room]+=MrNothing_bonus
    else:
        model.Add(RenJianYanHuo==0)
    #感知信息：迷迭香、黑键（夕、令、絮雨、爱丽丝、车尔尼未在技能表收录）
    GanZhi_Ros=model.NewIntVar(0,20,'GanZhi_Ros')
    if people_dir['Rosmontis']['owned']==True:
        Rosmontis_in_manu=model.NewBoolVar('Rosmontis_in_manu')
        model.Add(Rosmontis_in_manu==sum(X['Rosmontis'][r] for r in rooms if 'manufacture' in r))
        model.Add(GanZhi_Ros==Dorm_ops_num).OnlyEnforceIf(Rosmontis_in_manu)
        model.Add(GanZhi_Ros==0).OnlyEnforceIf(Rosmontis_in_manu.Not())
    else:
        model.Add(GanZhi_Ros==0)
    GanZhi_Eb=model.NewIntVar(0,20,'GanZhi_Eb')
    if people_dir['Ebenholz']['owned']==True:
        Ebenholz_in_trade=model.NewBoolVar('Ebenholz_in_trade')
        model.Add(Ebenholz_in_trade==sum(X['Ebenholz'][r] for r in rooms if 'trade' in r))
        model.Add(GanZhi_Eb==Dorm_ops_num).OnlyEnforceIf(Ebenholz_in_trade)
        model.Add(GanZhi_Eb==0).OnlyEnforceIf(Ebenholz_in_trade.Not())
    else:
        model.Add(GanZhi_Eb==0)
    GanZhiXinXi=model.NewIntVar(0,40,'GanZhiXinXi')
    model.Add(GanZhiXinXi==GanZhi_Ros+GanZhi_Eb)
    #乐感、徘徊旋律、怅惘和声：黑键
    if people_dir['Ebenholz']['owned']==True and people_dir['Ebenholz']['elite']==False:
        Eb_q=model.NewIntVar(0,10,'Eb_q')
        model.AddDivisionEquality(Eb_q,GanZhiXinXi,4)
        for room in rooms:
            if 'trade' in room:
                Eb_bonus=model.NewIntVar(0,10,f'Eb_bonus_{room}')
                model.Add(Eb_bonus==Eb_q).OnlyEnforceIf(X['Ebenholz'][room])
                model.Add(Eb_bonus==0).OnlyEnforceIf(X['Ebenholz'][room].Not())
                E[room]+=Eb_bonus
    elif people_dir['Ebenholz']['elite']==True:
        Eb_q=model.NewIntVar(0,20,'Eb_q')
        model.AddDivisionEquality(Eb_q,GanZhiXinXi,2)
        for room in rooms:
            if 'trade' in room:
                Eb_bonus=model.NewIntVar(0,20,f'Eb_bonus_{room}')
                model.Add(Eb_bonus==Eb_q).OnlyEnforceIf(X['Ebenholz'][room])
                model.Add(Eb_bonus==0).OnlyEnforceIf(X['Ebenholz'][room].Not())
                E[room]+=Eb_bonus
    #作战指导录像：红豆、机械师、霜叶、白雪、食铁兽
    ZuoZhanZhiDaoLuXiang_ops={'Vigna':2,'Mechanist':2,'Frostleaf':1,'Castle3':1,'ShiraYuki':1,'FEater':0}
    for room in rooms:
        if 'exp' in room:
            for op in ZuoZhanZhiDaoLuXiang_ops:
                if op_has_skill(ZuoZhanZhiDaoLuXiang_ops,op):
                    E[room]+=30*X[op][room]
    #拳击录像指导：断罪者、食铁兽
    QvanJiLuXiangZhiDao_ops={'Conviction':1,'FEater':1}
    for room in rooms:
        if 'exp' in room:
            for op in QvanJiLuXiangZhiDao_ops:
                if op_has_skill(QvanJiLuXiangZhiDao_ops,op):
                   E[room]+=35*X[op][room]
    #标准化α：夜刀、洋灰、褐果、历阵锐枪芬、石英
    BiaoZhunHua_Alpha_ops={'Yato':1,'Cement':2,'Meteor':2,'Chestnut':2,'FangTheFireSharpened':2,'Quartz':2}
    for room in rooms:
        if 'manufacture' in room:
            for op in BiaoZhunHua_Alpha_ops:
                if op_has_skill(BiaoZhunHua_Alpha_ops,op):
                    E[room]+=15*X[op][room]
    #标准化β：调香师、杰西卡、香草、史都华德、水月、海沫、罗比菈塔
    BiaoZhunHua_Beta_ops={'Perfumer':1,'Jassica':2,'Vanilla':2,'Steward':1,'Mizuki':1,'Highmore':1,'Roberta':1}
    for room in rooms:
        if 'manufacture' in room:
            for op in BiaoZhunHua_Beta_ops:
                if op_has_skill(BiaoZhunHua_Beta_ops,op):
                    E[room]+=25*X[op][room]
    #掘进工程：洋灰
    if people_dir['Cement']['elite']==True:
        for room in rooms:
            if 'manufacture' in room:
                C[room]+=10*X['Cement'][room]
    #我睡过了（等效5%效率）：机械师
    if people_dir['Mechanist']['elite']==True:
        for room in rooms:
            if 'manufacture' in room:
                E[room]+=5*X['Mechanist'][room]
    #午休好去处：MissChristina
    if people_dir['MissChristine']['owned']==True:
        for room in rooms:
            if 'manufacture' in room:
                C[room]+=10*X['MissChristine'][room]
    #盛餐的回报：Miss.Christine
    if people_dir['MissChristine']['elite']==True:
        if people_dir['Tragodia']['owned']==True:
            for room in rooms:
                if 'exp' in room:
                    MissChristine_Tragodia=model.NewBoolVar(f'MissChristine_Tragodia_{room}')
                    model.AddMultiplicationEquality(MissChristine_Tragodia,[X['MissChristine'][room],X['Tragodia'][room]])
                    E[room]+=30*MissChristine_Tragodia
    #机械精通αβ：阿兰娜
    Robots_in_electricroom_num=0
    for room in rooms:
        if 'electric' in room:
            for op in Robot_ops:
                Robots_in_electricroom_num+=get_var(op,room)
    if people_dir['Alanna']['owned']==True and people_dir['Alanna']['elite']==False:
        for room in rooms:
            if 'gold' in room:
                JiXieJingTong_bonus=model.NewIntVar(0,1000,f'JiXieJingTong_bonus_{room}')
                model.Add(JiXieJingTong_bonus==5*Robots_in_electricroom_num).OnlyEnforceIf(X['Alanna'][room])
                model.Add(JiXieJingTong_bonus==0).OnlyEnforceIf(X['Alanna'][room].Not())
                E[room]+=JiXieJingTong_bonus
    elif people_dir['Alanna']['elite']==True:
        for room in rooms:
            if 'gold' in room:
                JiXieJingTong_bonus=model.NewIntVar(0,1000,f'JiXieJingTong_bonus_{room}')
                model.Add(JiXieJingTong_bonus==10*Robots_in_electricroom_num).OnlyEnforceIf(X['Alanna'][room])
                model.Add(JiXieJingTong_bonus==0).OnlyEnforceIf(X['Alanna'][room].Not())
                E[room]+=JiXieJingTong_bonus
    #搭把手：阿兰娜
    if people_dir['Alanna']['elite']==True:
        if people_dir['Warmy']['owned']==True:
            for room in rooms:
                if 'gold' in room:
                    Alanna_Warmy=model.NewBoolVar(f'Alanna_Warmy_{room}')
                    model.AddMultiplicationEquality(Alanna_Warmy,[X['Alanna'][room],X['Warmy'][room]])
                    E[room]+=15*Alanna_Warmy
    #净味香氛：阿罗玛
    if people_dir['Aroma']['owned']==True:
        for room in rooms:
            if 'gold' in room:
                E[room]+=25*X['Aroma'][room]
    #例行清扫（与心情实际挂钩）：阿罗玛
    if people_dir['Aroma']['elite']==True:
        for room in rooms:
            if 'manufacture' in room:
                E[room]+=16*X['Aroma'][room]
    #小奇思：杏仁
    if people_dir['Almond']['owned']==True:
        for room in rooms:
            if 'gold' in room:
                E[room]+=25*X['Almond'][room]
    #挑大梁：杏仁
    BS_num=0
    for room in rooms:
        for op in BSSafe_ops:
            BS_num+=get_var(op,room)
    Bounded_BS_num=model.NewIntVar(0,3,'Bounded_BS_num')
    model.AddMinEquality(Bounded_BS_num,[BS_num,3])
    if people_dir['Almond']['elite']==True:
        for room in rooms:
            if 'gold' in room:
                Active_BS_Count=model.NewIntVar(0,3,f'Active_BS_Count_{room}')
                model.AddMultiplicationEquality(Active_BS_Count,[Bounded_BS_num,X['Almond'][room]])
                E[room]+=2*Active_BS_Count
    #虔信：雪猎
    if people_dir['SnowHunter']['owned']==True and people_dir['SnowHunter']['elite']==False:
        for room in rooms:
            if 'manufacture' in room:
                E[room]+=20*X['SnowHunter'][room]
    #独当一面：雪猎
    if people_dir['SnowHunter']['elite']==True:
        for room in rooms:
            if 'manufacture' in room:
                E[room]+=30*X['SnowHunter'][room]
    #磐蟹豆豆：豆苗
    if people_dir['Beanstalk']['owned']==True:
        for room in rooms:
            if 'manufacture' in room:
                E[room]+=15*X['Beanstalk'][room]
    #磐蟹阿盘：豆苗
    if people_dir['Beanstalk']['elite']==True:
        for room in rooms:
            if 'manufacture' in room:
                C[room]+=8*X['Beanstalk'][room]
    #仓库整备α：卡缇、米格鲁
    CangKuZhengBei_Alpha_ops={'Cardigan':2,'Beagle':2}
    for room in rooms:
        if 'manufacture' in room:
            for op in CangKuZhengBei_Alpha_ops:
                if op_has_skill(CangKuZhengBei_Alpha_ops,op):
                    C[room]+=6*X[op][room]
                    E[room]+=10*X[op][room]
    #仓库整备β：蛇屠箱、黑角
    CangKuZhengBei_Beta_ops={'Cuora':2,'NoirCorne':2}
    for room in rooms:
        if 'manufacture' in room:
            for op in CangKuZhengBei_Beta_ops:
                if op_has_skill(CangKuZhengBei_Beta_ops,op):
                    C[room]+=10*X[op][room]
                    E[room]+=10*X[op][room]
    #工匠精神αβ：火神
    if people_dir['Volcan']['owned']==True and people_dir['Volcan']['elite']==False:
        for room in rooms:
            if 'manufacture' in room:
                E[room]-=5*X['Volcan'][room]
                C[room]+=16*X['Volcan'][room]
    if people_dir['Volcan']['elite']==True:
        for room in rooms:
            if 'manufacture' in room:
                E[room]-=5*X['Volcan'][room]
                C[room]+=19*X['Volcan'][room]
                C_more_than_16_ops['Volcan']=19
    #模糊视线：铅踝
    if people_dir['Totter']['owned']==True:
        for room in rooms:
            if 'manufacture' in room:
                E[room]+=15*X['Totter'][room]
    #窗外雪啸：铅踝
    if people_dir['Totter']['elite']==True:
        for room in rooms:
            if 'manufacture' in room:
                E[room]+=5*X['Totter'][room]
                C[room]+=6*X['Totter'][room]
    #囤积者：泡泡
    if people_dir['Bubble']['owned']==True:
        for room in rooms:
            if 'manufacture' in room:
                C[room]+=10*X['Bubble'][room]
    #剪辑α：稀音
    if people_dir['Scene']['elite']==True:
        for room in rooms:
            if 'exp' in room:
                C[room]+=12*X['Scene'][room]
    #剪辑β：卡达
    if people_dir['Click']['elite']==True:
        for room in rooms:
            if 'exp' in room:
                C[room]+=15*X['Click'][room]
    #无畏豪情：娜仁图亚
    if people_dir['Narantuya']['owned']==True:
        for room in rooms:
            if 'manufacture' in room:
                C[room]+=10*X['Narantuya'][room]
    #齐心沙盗（与宿舍等级相关）：娜仁图亚
    if people_dir['Narantuya']['elite']==True:
        for room in rooms:
            if 'gold' in room:
                E[room]+=20*X['Narantuya'][room]
    #拾荒者：红云、清道夫
    ShiHuangZhe_ops={'Vermail':2,'Scavenger':1}
    for room in rooms:
        if 'manufacture' in room:
            for op in ShiHuangZhe_ops:
                if op_has_skill(ShiHuangZhe_ops,op):
                    C[room]+=8*X[op][room]
    #量体裁衣：裁度
    if people_dir['Figurino']['owned']==True and people_dir['Figurino']['elite']==False:
        for room in rooms:
            if 'manufacture' in room:
                E[room]+=20*X['Figurino'][room]
    #得心应手：裁度
    if people_dir['Figurino']['elite']==True:
        for room in rooms:
            if 'manufacture' in room:
                E[room]+=25*X['Figurino'][room]
                C[room]+=6*X['Figurino'][room]
    #金属工艺α：夜烟、斑点、引星棘刺、温米、苍苔
    JinShuGongYi_Alpha_ops={'Haze':2,'Spot':1,'ThronsTheLodestar':2,'Warmy':1,'Bryophyta':2}
    for room in rooms:
        if 'gold' in room:
            for op in JinShuGongYi_Alpha_ops:
                if op_has_skill(JinShuGongYi_Alpha_ops,op):
                    E[room]+=30*X[op][room]
    #金属工艺β：砾
    JinShuGongYi_Beta_ops={'Gravel':1}
    JinShuGongYi_ops={**JinShuGongYi_Alpha_ops,**JinShuGongYi_Beta_ops}
    for room in rooms:
        if 'gold' in room:
            for op in JinShuGongYi_Beta_ops:
                if op_has_skill(JinShuGongYi_Beta_ops,op):
                    E[room]+=35*X[op][room]
    #行动派：钼铅
    if people_dir['Wulfenite']['owned']==True:
        for room in rooms:
            if 'manufacture' in room:
                C[room]-=8*X['Wulfenite'][room]
                E[room]+=20*X['Wulfenite'][room]
    #麻烦制造者：泡普卡
    if people_dir['Popukar']['owned']==True:
        for room in rooms:
            if 'manufacture' in room:
                E[room]+=25*X['Popukar'][room]
                C[room]-=12*X['Popukar'][room]
    #巡线框架：承曦格雷伊（精零）
    #无人机上限暂时按照235计算
    if people_dir['GreyyTheLightningbearer']['owned']==True:
        for room in rooms:
            if 'electric' in room:
                E[room]+=23*X['GreyyTheLightningbearer'][room]
    #晨曦：承曦格雷伊
    if people_dir['GreyyTheLightningbearer']['elite']==True:
        Greyy_in_electric=sum(X['GreyyTheLightningbearer'][room] for room in rooms if 'electric' in room)
        Z_ChenXi=model.NewBoolVar('Z_ChenXi')
        model.Add(Robots_in_electricroom_num==0).OnlyEnforceIf(Z_ChenXi)
        model.Add(Robots_in_electricroom_num>=1).OnlyEnforceIf(Z_ChenXi.Not())
        Z_Active=model.NewBoolVar('Z_Active_Greyy')
        model.AddMultiplicationEquality(Z_Active,[Z_ChenXi,Greyy_in_electric])
        ElectricRoomNum+=Z_Active
    #镜中影：酒神
    if people_dir['Tragodia']['owned']==True and people_dir['Tragodia']['elite']==False:
        for room in rooms:
            if 'exp' in room:
                E[room]+=20*X['Tragodia'][room]
    #戏中人：酒神
    if people_dir['Tragodia']['elite']==True:
        for room in rooms:
            if 'exp' in room:
                E[room]+=35*X['Tragodia'][room]
    #公证所教习αβ：圣约送葬人
    if people_dir['ExecutorTheExFoedere']['owned']==True and people_dir['ExecutorTheExFoedere']['elite']==False:
        for room in rooms:
            if 'exp' in room:
                E[room]+=20*X['ExecutorTheExFoedere'][room]
    elif people_dir['ExecutorTheExFoedere']['elite']==True:
        for room in rooms:
            if 'exp' in room:
                E[room]+=30*X['ExecutorTheExFoedere'][room]
    #合理利用：圣约送葬人
    if people_dir['ExecutorTheExFoedere']['elite']==True:
        for room in rooms:
            if 'exp' in room:
                C[room]+=4*X['ExecutorTheExFoedere'][room]
    #逆境荣光：弑君者
    if people_dir['Crownslayer']['elite']==True:
        for room in rooms:
            if 'exp' in room:
                E[room]+=35*X['Crownslayer'][room]
    #连轴转：裂响
    if people_dir['Crackborne']['elite']==True:
        for room in rooms:
            if 'exp' in room:
                E[room]+=35*X['Crackborne'][room]
    #胜利之计：帕拉斯
    if people_dir['Pallas']['elite']==True:
        for room in rooms:
            if 'exp' in room:
                E[room]+=25*X['Pallas'][room]
    #智慧之境：帕拉斯
    if people_dir['Pallas']['owned']==True:
        for room in rooms:
            if 'manufacture' in room:
                C[room]+=8*X['Pallas'][room]
    #造价高昂：娜斯提（此处或许可使用AddMinEquality进行优化，但是这不重要）
    RhineLab_num=0
    for room in rooms:
        for op in RhineLab_ops:
            RhineLab_num+=get_var(op,room)
    if people_dir['Nasti']['elite']==True:
        RhineLab_num_more_than_5=model.NewBoolVar('RhineLab_num_more_than_5')
        RhineLab_num_less_than_5=model.NewBoolVar('RhineLab_num_less_than_5')
        ZaoJiaGaoAng_bonus=model.NewIntVar(0,15,'ZaoJiaGaoAng_bonus')
        model.Add(RhineLab_num_less_than_5+RhineLab_num_more_than_5==1)
        model.Add(RhineLab_num<=5).OnlyEnforceIf(RhineLab_num_less_than_5)
        model.Add(RhineLab_num>5).OnlyEnforceIf(RhineLab_num_more_than_5)
        model.Add(ZaoJiaGaoAng_bonus==3*RhineLab_num).OnlyEnforceIf(RhineLab_num_less_than_5)
        model.Add(ZaoJiaGaoAng_bonus==15).OnlyEnforceIf(RhineLab_num_more_than_5)
        for room in rooms:
            if 'gold' in room:
                Actual_ZaoJiaGaoAng_bonus=model.NewIntVar(0,15,f'Actual_ZaoJiaGaoAng_bonus_{room}')
                model.Add(Actual_ZaoJiaGaoAng_bonus==ZaoJiaGaoAng_bonus).OnlyEnforceIf(X['Nasti'][room])
                model.Add(Actual_ZaoJiaGaoAng_bonus==0).OnlyEnforceIf(X['Nasti'][room].Not())
                E[room]+=Actual_ZaoJiaGaoAng_bonus
    #打工心得：苍苔
    if people_dir['Bryophyta']['elite']==True:
        for room in rooms:
            if 'manufacture' in room:
                JinShuGongYi_num=0
                for op in JinShuGongYi_ops.keys():
                    if op_has_skill(JinShuGongYi_ops,op):
                        JinShuGongYi_num+=get_var(op,room)
                DaGongXinDe_bonus=model.NewIntVar(0,15,f'DaGongXinDe_bonus_{room}')
                model.Add(DaGongXinDe_bonus==5*JinShuGongYi_num).OnlyEnforceIf(X['Bryophyta'][room])
                model.Add(DaGongXinDe_bonus==0).OnlyEnforceIf(X['Bryophyta'][room].Not())
                E[room]+=DaGongXinDe_bonus
    #莱茵科技α：星源、白面鸮、赫默
    LaiYinKeJi_Alpha_ops={'Astgenne':0,'Ptilopsis':0,'Silence':0}
    for room in rooms:
        if 'manufacture' in room:
            for op in LaiYinKeJi_Alpha_ops:
                if op_has_skill(LaiYinKeJi_Alpha_ops,op):
                    E[room]+=15*X[op][room]
    #莱茵科技β：多萝西、娜斯提、星源、溯光星源、白面鸮、赫默
    LaiYinKeJi_Beta_ops={'Dorothy':1,'Nasti':0,'Astgenne':1,'AstgenneTheLightchaser':1,'Ptilopsis':1,'Silence':1}
    for room in rooms:
        if 'manufacture' in room:
            for op in LaiYinKeJi_Beta_ops:
                if op_has_skill(LaiYinKeJi_Beta_ops,op):
                    E[room]+=25*X[op][room]
    #莱茵科技γ：淬羽赫默
    if people_dir['SilenceTheParadigmatic']['elite']==True:
        for room in rooms:
            if 'manufacture' in room:
                E[room]+=30*X['SilenceTheParadigmatic'][room]
    #源石技艺理论应用：多萝西
    LaiYinKeJi_num_dir={}
    for room in rooms:
        LaiYinKeJi_num_dir[room]=0
        if 'manufacture' in room:
            LaiYinKeJi_skill_count=0
            for op in LaiYinKeJi_Alpha_ops:
                if op_has_skill(LaiYinKeJi_Alpha_ops,op):
                    LaiYinKeJi_skill_count+=get_var(op,room)
            for op in LaiYinKeJi_Beta_ops:
                if op_has_skill(LaiYinKeJi_Beta_ops,op):
                    LaiYinKeJi_skill_count+=get_var(op,room)
            if people_dir['SilenceTheParadigmatic']['elite']==True:
                LaiYinKeJi_skill_count+=X['SilenceTheParadigmatic'][room]
            LaiYinKeJi_num_dir[room]=LaiYinKeJi_skill_count
    if people_dir['Dorothy']['owned']==True:
        for room in rooms:
            if 'manufacture' in room:
                LaiYinKeJi_skill_num=LaiYinKeJi_num_dir[room]
                YuanShiJiYiLiLunYingYong_bonus=model.NewIntVar(0,15,f'YuanShiJiYiLiLunYingYong_bonus_{room}')
                model.Add(YuanShiJiYiLiLunYingYong_bonus==5*LaiYinKeJi_skill_num).OnlyEnforceIf(X['Dorothy'][room])
                model.Add(YuanShiJiYiLiLunYingYong_bonus==0).OnlyEnforceIf(X['Dorothy'][room].Not())
                E[room]+=YuanShiJiYiLiLunYingYong_bonus
    #勘探背包：溯光星源
    if people_dir['AstgenneTheLightchaser']['owned']==True:
        for room in rooms:
            if 'manufacture' in room:
                KanTanBeiBao_num=LaiYinKeJi_num_dir[room]
                KanTanBeiBao_bonus=model.NewIntVar(0,15,f'KanTanBeiBao_bonus_{room}')
                model.Add(KanTanBeiBao_bonus==5*KanTanBeiBao_num).OnlyEnforceIf(X['AstgenneTheLightchaser'][room])
                model.Add(KanTanBeiBao_bonus==0).OnlyEnforceIf(X['AstgenneTheLightchaser'][room].Not())
                C[room]+=KanTanBeiBao_bonus
    #手艺人（视训练室等级提升效率，暂时定为30%）：维伊
    if people_dir['Вий']['elite']==True:
        for room in rooms:
            if 'manufacture' in room:
                E[room]+=30*X['Вий'][room]
    #差遣使魔αβ：玛露西尔
    if people_dir['Marcille']['owned']==True and people_dir['Marcille']['elite']==False:
        for room in rooms:
            if 'manufacture' in room:
                E[room]+=20*X['Marcille'][room]
    if people_dir['Marcille']['elite']==True:
        for room in rooms:
            if 'manufacture' in room:
                E[room]+=30*X['Marcille'][room]
    #咪波制造型：梅尔
    if people_dir['Mayer']['elite']==True:
        for room in rooms:
            if 'manufacture' in room:
                E[room]+=30*X['Mayer'][room]
    #红松骑士团α：灰毫、远牙、野鬃
    HongSongQiShiTuan_Alpha_ops={'Ashlock':0,'Fartooth':0,'WildMane':0}
    for room in rooms:
        if 'manufacture' in room:
            for op in HongSongQiShiTuan_Alpha_ops:
                if op_has_skill(HongSongQiShiTuan_Alpha_ops,op):
                    E[room]+=15*X[op][room]
    ##红松骑士团α：灰毫、远牙、野鬃
    HongSongQiShiTuan_Beta_ops={'Ashlock':1,'Fartooth':1,'WildMane':1}
    for room in rooms:
        if 'manufacture' in room:
            for op in HongSongQiShiTuan_Beta_ops:
                if op_has_skill(HongSongQiShiTuan_Beta_ops,op):
                    E[room]+=25*X[op][room]
    #意识兼容：海沫
    BiaoZhunHua_num_dir={}
    for room in rooms:
        if 'manufacture' in room:
            BiaoZhunHua_num=0
            for op in BiaoZhunHua_Alpha_ops:
                if op_has_skill(BiaoZhunHua_Alpha_ops,op):
                    BiaoZhunHua_num+=get_var(op,room)
            for op in BiaoZhunHua_Beta_ops:
                if op_has_skill(BiaoZhunHua_Beta_ops,op):
                    BiaoZhunHua_num+=get_var(op,room)
            if people_dir['Highmore']['owned']==True:
                YiShiJianRong_num=0
                BiaoZhunHua_num_final=model.NewIntVar(0,3,f'BiaoZhunHua_num_final_{room}')
                for op in LaiYinKeJi_Alpha_ops:
                    if op_has_skill(LaiYinKeJi_Alpha_ops,op):
                        YiShiJianRong_num+=get_var(op,room)
                for op in LaiYinKeJi_Beta_ops:
                    if op_has_skill(LaiYinKeJi_Beta_ops,op):
                        YiShiJianRong_num+=get_var(op,room)
                if people_dir['SilenceTheParadigmatic']['elite']==True:
                    YiShiJianRong_num+=get_var('SilenceTheParadigmatic',room)
                for op in HongSongQiShiTuan_Alpha_ops:
                    if op_has_skill(HongSongQiShiTuan_Alpha_ops,op):
                        YiShiJianRong_num+=get_var(op,room)
                for op in HongSongQiShiTuan_Beta_ops:
                    if op_has_skill(HongSongQiShiTuan_Beta_ops,op):
                        YiShiJianRong_num+=get_var(op,room)
                model.Add(BiaoZhunHua_num_final==BiaoZhunHua_num+YiShiJianRong_num).OnlyEnforceIf(X['Highmore'][room])
                model.Add(BiaoZhunHua_num_final==BiaoZhunHua_num).OnlyEnforceIf(X['Highmore'][room].Not())
                BiaoZhunHua_num_dir[room]=BiaoZhunHua_num_final
            else:
                BiaoZhunHua_num_dir[room]=BiaoZhunHua_num
    #意识协议：水月
    if people_dir['Mizuki']['owned']==True:
        for room in rooms:
            if 'manufacture' in room:
                YiShiXieYi_num=BiaoZhunHua_num_dir[room]
                YiShiXieYi_bonus=model.NewIntVar(0,15,f'YiShiXieYi_bonus_{room}')
                model.Add(YiShiXieYi_bonus==5*YiShiXieYi_num).OnlyEnforceIf(X['Mizuki'][room])
                model.Add(YiShiXieYi_bonus==0).OnlyEnforceIf(X['Mizuki'][room].Not())
                E[room]+=YiShiXieYi_bonus
    #重聚时光：历阵锐枪芬
    if people_dir['FangTheFireSharpened']['elite']==True:
        for room in rooms:
            if 'manufacture' in room:
                A1_num=0
                ChongJvShiGuang_bonus=model.NewIntVar(0,20,f'A1_num_bonus_{room}')
                for op in A1_team_ops:
                    A1_num+=get_var(op,room)
                model.Add(ChongJvShiGuang_bonus==10*A1_num).OnlyEnforceIf(X['FangTheFireSharpened'][room])
                model.Add(ChongJvShiGuang_bonus==0).OnlyEnforceIf(X['FangTheFireSharpened'][room].Not())
                E[room]+=ChongJvShiGuang_bonus
    #可靠助手：贝娜
    if people_dir['Bena']['owned']==True:
        for room in rooms:
            if 'manufacture' in room:
                C_more_than_16_ops['Bena']=17
                E[room]-=20*X['Bena'][room]
                C[room]+=17*X['Bena'][room]
    #等不及（与心情相关）：刻俄柏
    if people_dir['Ceobe']['elite']==True:
        for room in rooms:
            if 'manufacture' in room:
                E[room]+=24*X['Ceobe'][room]
    #都想要：刻俄柏
    if people_dir['Ceobe']['owned']==True:
        for room in rooms:
            if 'manufacture' in room:
                C[room]+=8*X['Ceobe'][room]
    #战阵领袖：怒潮凛冬
    if people_dir['ZimaTheRagingTide']['owned']==True and people_dir['ZimaTheRagingTide']['elite']==False:
        for room in rooms:
            if 'exp' in room:
                E[room]+=30*X['ZimaTheRagingTide'][room]
    #情同手足：怒潮凛冬
    if people_dir['ZimaTheRagingTide']['elite']==True:
        for room in rooms:
            if 'exp' in room:
                E[room]+=30*X['ZimaTheRagingTide'][room]
                Ursus_students_num=0
                Has_Ursus_students=model.NewBoolVar(f'Has_Ursus_students_{room}')
                Has_QingTongShouZu_bonus=model.NewBoolVar(f'Has_QingTongShouZu_bonus_{room}')
                for op in Ursus_students_ops:
                    Ursus_students_num+=get_var(op,room)
                model.Add(Ursus_students_num>=1).OnlyEnforceIf(Has_Ursus_students)
                model.Add(Ursus_students_num==0).OnlyEnforceIf(Has_Ursus_students.Not())
                model.AddMultiplicationEquality(Has_QingTongShouZu_bonus,[Has_Ursus_students,X['ZimaTheRagingTide'][room]])
                E[room]+=10*Has_QingTongShouZu_bonus
    #患难拍档:烈夏
    if people_dir['Лето']['elite']==True:
        Gumi_in_trade_room=model.NewBoolVar('Gumi_in_trade_room')
        Gumi_in_trade_room_int=0
        for room in rooms:
            if 'trade' in room:
                Gumi_in_trade_room_int+=get_var('Gumi',room)
        model.Add(Gumi_in_trade_room_int==1).OnlyEnforceIf(Gumi_in_trade_room)
        model.Add(Gumi_in_trade_room_int==0).OnlyEnforceIf(Gumi_in_trade_room.Not())
        for room in rooms:
            if 'exp' in room:
                Has_HuanNanPaiDang_bonus=model.NewBoolVar(f'Has_HuanNanPaiDang_bonus_{room}')
                model.AddMultiplicationEquality(Has_HuanNanPaiDang_bonus,[Gumi_in_trade_room,X['Лето'][room]])
                E[room]+=35*Has_HuanNanPaiDang_bonus
    #延时摄影（与慢性子等价，取23）：稀音
    if people_dir['Scene']['owned']==True:
        for room in rooms:
            if 'manufacture' in room:
                E[room]+=23*X['Scene'][room]
    #特立独行：石棉
    if people_dir['Asbestos']['owned']==True:
        for room in rooms:
            if 'manufacture' in room:
                E[room]+=25*X['Asbestos'][room]
                C[room]-=12*X['Asbestos'][room]
    #探险者：石棉
    if people_dir['Asbestos']['elite']==True:
        for room in rooms:
            if 'manufacture' in room:
                C[room]+=16*X['Asbestos'][room]
    #收纳达人：钼铅
    if people_dir['Wulfenite']['elite']==True:
        for room in rooms:
            if 'manufacture' in room:
                C[room]+=16*X['Wulfenite'][room]
    #实干的寡言者：导火索（乌萨斯特饮由战车提供，暂未建模）
    if people_dir['Fuze']['elite']==True:
        for room in rooms:
            if 'manufacture' in room:
                E[room]+=20*X['Fuze'][room]
    #可靠的随从们：泰拉大陆调查团（木天蓼由火龙S黑角、麒麟R夜刀提供，暂未建模）
    if people_dir['TerraResearchCommission']['elite']==True:
        for room in rooms:
            if 'manufacture' in room:
                E[room]+=5*X['TerraResearchCommission'][room]
                C[room]+=8*X['TerraResearchCommission'][room]
    #社群的意义：结城理（岳羽由加莉、虎狼丸未在技能表收录）
    if people_dir['MakotoYuki']['elite']==True:
        SEES_num=0
        for r in rooms:
            for op in SEES_ops:
                SEES_num+=get_var(op,r)
        Bounded_SEES_num=model.NewIntVar(0,4,'Bounded_SEES_num')
        model.AddMinEquality(Bounded_SEES_num,[SEES_num,4])
        for room in rooms:
            if 'manufacture' in room:
                E[room]+=20*X['MakotoYuki'][room]
                SheQunDeYiYi_bonus=model.NewIntVar(0,20,f'SheQunDeYiYi_bonus_{room}')
                model.Add(SheQunDeYiYi_bonus==5*Bounded_SEES_num).OnlyEnforceIf(X['MakotoYuki'][room])
                model.Add(SheQunDeYiYi_bonus==0).OnlyEnforceIf(X['MakotoYuki'][room].Not())
                E[room]+=SheQunDeYiYi_bonus
    #绘图设计、机械辅助αβ（视全部基础与右侧设施均为满级3级，共64个工程机器人）：至简
    gongcheng_robots=min(64,37+3*len([r for r in rooms if 'dorm' not in r]))
    if people_dir['Minimalist']['owned']==True and people_dir['Minimalist']['elite']==False:
        for room in rooms:
            if 'manufacture' in room:
                E[room]+=(gongcheng_robots//16)*5*X['Minimalist'][room]
    elif people_dir['Minimalist']['elite']==True:
        for room in rooms:
            if 'manufacture' in room:
                E[room]+=(gongcheng_robots//8)*5*X['Minimalist'][room]
    #“滴滴，启动！”：正义骑士号
    if people_dir['JusticeKnight']['elite']==True and people_dir['WildMane']['owned']==True:
        JusticeKnight_in_electric=model.NewBoolVar('JusticeKnight_in_electric')
        model.Add(JusticeKnight_in_electric==sum(X['JusticeKnight'][r] for r in rooms if 'electric' in r))
        for room in rooms:
            if 'manufacture' in room:
                Didi_bonus=model.NewBoolVar(f'Didi_bonus_{room}')
                model.AddMultiplicationEquality(Didi_bonus,[JusticeKnight_in_electric,X['WildMane'][room]])
                E[room]+=5*Didi_bonus
    #古老巫术、逐水草、问枯荣：截云
    if people_dir['Jieyun']['owned']==True and people_dir['Jieyun']['elite']==False:
        WuShuJieJing=model.NewIntVar(0,4,'WuShuJieJing_alpha')
        model.AddDivisionEquality(WuShuJieJing,RenJianYanHuo,5)
        for room in rooms:
            if 'manufacture' in room:
                Jieyun_bonus=model.NewIntVar(0,4,f'Jieyun_bonus_{room}')
                model.Add(Jieyun_bonus==WuShuJieJing).OnlyEnforceIf(X['Jieyun'][room])
                model.Add(Jieyun_bonus==0).OnlyEnforceIf(X['Jieyun'][room].Not())
                E[room]+=Jieyun_bonus
    elif people_dir['Jieyun']['elite']==True:
        WuShuJieJing=model.NewIntVar(0,4,'WuShuJieJing_beta')
        model.AddDivisionEquality(WuShuJieJing,RenJianYanHuo,5)
        for room in rooms:
            if 'manufacture' in room:
                Jieyun_bonus=model.NewIntVar(0,8,f'Jieyun_bonus_{room}')
                model.Add(Jieyun_bonus==2*WuShuJieJing).OnlyEnforceIf(X['Jieyun'][room])
                model.Add(Jieyun_bonus==0).OnlyEnforceIf(X['Jieyun'][room].Not())
                E[room]+=Jieyun_bonus
    #春雷响，万物长（心情技能）、稻禾厚，顺秋收：黍
    if people_dir['Shu']['elite']==True:
        Shu_q=model.NewIntVar(0,6,'Shu_q')
        model.AddDivisionEquality(Shu_q,RenJianYanHuo,3)
        for room in rooms:
            if 'manufacture' in room:
                Shu_bonus=model.NewIntVar(0,6,f'Shu_bonus_{room}')
                model.Add(Shu_bonus==Shu_q).OnlyEnforceIf(X['Shu'][room])
                model.Add(Shu_bonus==0).OnlyEnforceIf(X['Shu'][room].Not())
                E[room]+=Shu_bonus
    #超感、念力、意识实体：迷迭香
    if people_dir['Rosmontis']['owned']==True and people_dir['Rosmontis']['elite']==False:
        Ros_q=model.NewIntVar(0,20,'Ros_q')
        model.AddDivisionEquality(Ros_q,GanZhiXinXi,2)
        for room in rooms:
            if 'manufacture' in room:
                Ros_bonus=model.NewIntVar(0,20,f'Ros_bonus_{room}')
                model.Add(Ros_bonus==Ros_q).OnlyEnforceIf(X['Rosmontis'][room])
                model.Add(Ros_bonus==0).OnlyEnforceIf(X['Rosmontis'][room].Not())
                E[room]+=Ros_bonus
    elif people_dir['Rosmontis']['elite']==True:
        for room in rooms:
            if 'manufacture' in room:
                Ros_bonus=model.NewIntVar(0,40,f'Ros_bonus_{room}')
                model.Add(Ros_bonus==GanZhiXinXi).OnlyEnforceIf(X['Rosmontis'][room])
                model.Add(Ros_bonus==0).OnlyEnforceIf(X['Rosmontis'][room].Not())
                E[room]+=Ros_bonus
    #意想不到的美味（需森西提供魔物料理，暂未建模）：玛露西尔
    #源石类配方技能（当前仅建模贵金属与作战记录制造站，暂未建模源石制造站）：
    #地灵（地质学β+35%）、月见夜（源石工艺α+30%）、炎熔（源石工艺β+35%）、薄绿（地质学α+30%）、褐果（地质学α+30%）、艾雅法拉（火山学家+35%）、谬因（源岩解析+35%）、锡兰（源石研究+35%）
    #脉冲电弧αβ：雷蛇
    MaiChongDianHu_Alpha_ops={'Liskarm':0}
    for room in rooms:
        if 'electric' in room:
            for op in MaiChongDianHu_Alpha_ops:
                if op_has_skill(MaiChongDianHu_Alpha_ops,op):
                    E[room]+=15*X[op][room]
    MaiChongDianHu_Beta_ops={'Liskarm':1}
    for room in rooms:
        if 'electric' in room:
            for op in MaiChongDianHu_Beta_ops:
                if op_has_skill(MaiChongDianHu_Beta_ops,op):
                    E[room]+=20*X[op][room]
    #热能充能α：煌、炎熔、伊芙利特
    ReNengChongNeng_Alpha_ops={'Blaze':2,'Lava':2,'Ifrit':0}
    for room in rooms:
        if 'electric' in room:
            for op in ReNengChongNeng_Alpha_ops:
                if op_has_skill(ReNengChongNeng_Alpha_ops,op):
                    E[room]+=10*X[op][room]
    #热能充能γ：烛煌、炎狱炎熔
    ReNengChongNeng_Beta_ops={'BlazeTheIgnitingSpark':1,'LavaThePurgatory':1}
    for room in rooms:
        if 'electric' in room:
            for op in ReNengChongNeng_Beta_ops:
                if op_has_skill(ReNengChongNeng_Beta_ops,op):
                    E[room]+=20*X[op][room]
    #穹顶物流管理αβ：海霓
    if people_dir['Lucilla']['owned']==True and people_dir['Lucilla']['elite']==False:
        for room in rooms:
            if 'electric' in room:
                E[room]+=15*X['Lucilla'][room]
    elif people_dir['Lucilla']['elite']==True:
        for room in rooms:
            if 'electric' in room:
                E[room]+=20*X['Lucilla'][room]
    #高热充能：伊芙利特
    if people_dir['Ifrit']['elite']==True:
        for room in rooms:
            if 'electric' in room:
                E[room]+=15*X['Ifrit'][room]
    #鸡电工程：GALLUS2
    if people_dir['GALLUS2']['owned']==True:
        for room in rooms:
            if 'electric' in room:
                E[room]+=10*X['GALLUS2'][room]
    #鸡励机制：GALLUS2
    if people_dir['GALLUS2']['elite']==True:
        for room in rooms:
            if 'electric' in room:
                Has_Robots=model.NewBoolVar(f'Has_Robots_{room}')
                model.Add(Robots_in_electricroom_num>=1).OnlyEnforceIf(Has_Robots)
                model.Add(Robots_in_electricroom_num==0).OnlyEnforceIf(Has_Robots.Not())
                E[room]+=5*Has_Robots
    #充能中：Confess47
    if people_dir['Confess47']['owned']==True:
        for room in rooms:
            if 'electric' in room:
                E[room]+=10*X['Confess47'][room]
    #维护中：Confess47
    if people_dir['Confess47']['elite']==True:
        Laterano_in_electricroom_num=0
        for room in rooms:
            if 'electric' in room:
                for op in Laterano_ops:
                    Laterano_in_electricroom_num+=get_var(op,room)
        for room in rooms:
            if 'electric' in room:
                Laterano_in_electricroom=model.NewBoolVar(f'Laterano_in_electricroom_{room}')
                model.Add(Laterano_in_electricroom_num>=2).OnlyEnforceIf(Laterano_in_electricroom)
                model.Add(Laterano_in_electricroom_num<=1).OnlyEnforceIf(Laterano_in_electricroom.Not())
                WeiHuZhong_bonus=model.NewIntVar(0,5,f'WeiHuZhong_bonus_{room}')
                Has_WeiHuZhong_bonus=model.NewBoolVar(f'Has_WeiHuZhong_bonus_{room}')
                model.AddMultiplicationEquality(Has_WeiHuZhong_bonus,[Laterano_in_electricroom,X['Confess47'][room]])
                model.Add(WeiHuZhong_bonus==5).OnlyEnforceIf(Has_WeiHuZhong_bonus)
                model.Add(WeiHuZhong_bonus==0).OnlyEnforceIf(Has_WeiHuZhong_bonus.Not())
                E[room]+=WeiHuZhong_bonus
    #灯塔供能模块：深靛
    if people_dir['Indigo']['elite']==True:
        for room in rooms:
            if 'electric' in room:
                E[room]+=15*X['Indigo'][room]
    #技术交流αβ：空构
    if people_dir['Spuria']['owned']==True and people_dir['Spuria']['elite']==False:
        for room in rooms:
            if 'electric' in room:
                E[room]+=14*X['Spuria'][room]
    elif people_dir['Spuria']['elite']==True:
        for room in rooms:
            if 'electric' in room:
                E[room]+=20*X['Spuria'][room]
    #备用能源：Lancet2、THRMEX、Castle3、Friston3、正义骑士号
    BeiYongNengYuan_ops={'Lancet2':2,'THRMEX':2,'Castle3':2,'Friston3':2,'JusticeKnight':2}
    for room in rooms:
        if 'electric' in room:
            for op in BeiYongNengYuan_ops:
                if op_has_skill(BeiYongNengYuan_ops,op):
                    E[room]+=10*X[op][room]
    #能工巧匠：格雷伊
    if people_dir['Greyy']['owned']==True:
        for room in rooms:
            if 'electric' in room:
                E[room]+=20*X['Greyy'][room]
    #清洁能源：清流
    if people_dir['PureStream']['owned']==True:
        for room in rooms:
            if 'electric' in room:
                E[room]+=15*X['PureStream'][room]
    #设备维护：阿消、布丁
    SheBeiWeiHu_ops={'Shaw':1,'Pudding':2}
    for room in rooms:
        if 'electric' in room:
            for op in SheBeiWeiHu_ops:
                if op_has_skill(SheBeiWeiHu_ops,op):
                    E[room]+=15*X[op][room]
    #电磁充能α：异客、格劳克斯、澄闪
    DianCiChongNeng_Alpha_ops={'Passenger':0,'Glaucus':0,'Goldenglow':0}
    for room in rooms:
        if 'electric' in room:
            for op in DianCiChongNeng_Alpha_ops:
                if op_has_skill(DianCiChongNeng_Alpha_ops,op):
                    E[room]+=10*X[op][room]
    #聚能：异客；电磁充能β：格劳克斯
    DianCiChongNeng_Beta_ops={'Passenger':1,'Glaucus':1}
    for room in rooms:
        if 'electric' in room:
            for op in DianCiChongNeng_Beta_ops:
                if op_has_skill(DianCiChongNeng_Beta_ops,op):
                    E[room]+=15*X[op][room]
    #电荷释放：澄闪
    if people_dir['Goldenglow']['elite']==True:
        for room in rooms:
            if 'electric' in room:
                E[room]+=20*X['Goldenglow'][room]
    #光能充能α：深靛
    if people_dir['Indigo']['owned']==True and people_dir['Indigo']['elite']==False:
        for room in rooms:
            if 'electric' in room:
                E[room]+=10*X['Indigo'][room]
    #澎湃紊流：协律
    if people_dir['Akkord']['owned']==True and people_dir['Akkord']['elite']==False:
        for room in rooms:
            if 'electric' in room:
                E[room]+=10*X['Akkord'][room]
    elif people_dir['Akkord']['elite']==True:
        for room in rooms:
            if 'electric' in room:
                E[room]+=15*X['Akkord'][room]
    #雷法专精：司霆惊蛰
    if people_dir['LeiziTheThunderbringer']['owned']==True:
        for room in rooms:
            if 'electric' in room:
                E[room]+=10*X['LeiziTheThunderbringer'][room]
    #合法窃电：天空盒；迟到前六分钟：时隙
    for op in ['Skybox','Timeslot']:
        if people_dir[op]['elite']==True:
            for room in rooms:
                if 'electric' in room:
                    E[room]+=20*X[op][room]
    #挽歌充能α：PhonoR-0（咒文共鸣需逻各斯进驻训练室协助位，暂未建模）
    if people_dir['PhonoR0']['owned']==True:
        for room in rooms:
            if 'electric' in room:
                E[room]+=10*X['PhonoR0'][room]
    #灵河充能α、灵河共鸣（视宿舍为4间5级，共20级）：菲莱
    if people_dir['Philae']['owned']==True:
        for room in rooms:
            if 'electric' in room:
                E[room]+=10*X['Philae'][room]
    if people_dir['Philae']['elite']==True:
        for room in rooms:
            if 'electric' in room:
                E[room]+=10*X['Philae'][room]
    #机械工学：埃癸斯
    if people_dir['Aegis']['owned']==True:
        MakotoYuki_in_manu=model.NewBoolVar('MakotoYuki_in_manu')
        if people_dir['MakotoYuki']['owned']==True:
            model.Add(MakotoYuki_in_manu==sum(X['MakotoYuki'][r] for r in rooms if 'manufacture' in r))
        else:
            model.Add(MakotoYuki_in_manu==0)
        for room in rooms:
            if 'electric' in room:
                E[room]+=15*X['Aegis'][room]
                Aegis_Makoto=model.NewBoolVar(f'Aegis_Makoto_{room}')
                model.AddMultiplicationEquality(Aegis_Makoto,[X['Aegis'][room],MakotoYuki_in_manu])
                E[room]+=5*Aegis_Makoto
    #生态科主任：缪尔赛思
    if people_dir['Muelsyse']['elite']==True:
        RhineLab_excl_Muelsyse=0
        for r in rooms:
            for op in RhineLab_ops:
                if op!='Muelsyse':
                    RhineLab_excl_Muelsyse+=get_var(op,r)
        Bounded_RhineLab_excl=model.NewIntVar(0,5,'Bounded_RhineLab_excl_Muelsyse')
        model.AddMinEquality(Bounded_RhineLab_excl,[RhineLab_excl_Muelsyse,5])
        for room in rooms:
            if 'electric' in room:
                E[room]+=10*X['Muelsyse'][room]
                ShengTaiKeZhuRen_bonus=model.NewIntVar(0,15,f'ShengTaiKeZhuRen_bonus_{room}')
                model.Add(ShengTaiKeZhuRen_bonus==3*Bounded_RhineLab_excl).OnlyEnforceIf(X['Muelsyse'][room])
                model.Add(ShengTaiKeZhuRen_bonus==0).OnlyEnforceIf(X['Muelsyse'][room].Not())
                E[room]+=ShengTaiKeZhuRen_bonus
    ##非独立乘区最后加成技能
    #再生能源（根据设施数量提供加成）：清流
    ZaiShengNengYuan_dir={}#设施加成字典
    for room in rooms:
        ZaiShengNengYuan_dir[room]=0
    if people_dir['PureStream']['elite']==True:
        for room in rooms:
            if 'gold' in room:
                ZaiShengNengYuan_bonus=model.NewIntVar(0,120,f'ZaiShengNengYuan_bonus_{room}')
                model.Add(ZaiShengNengYuan_bonus==20*TradeRoomNum*X['PureStream'][room])
                ZaiShengNengYuan_dir[room]=ZaiShengNengYuan_bonus
                E[room]+=ZaiShengNengYuan_bonus
    #原质塑金副产物（根据设施数量提供加成）：引星棘刺
    YuanZhiSuJinFuChanWu_dir={}
    for room in rooms:
        YuanZhiSuJinFuChanWu_dir[room]=0
    if people_dir['ThronsTheLodestar']['elite']==True:
        for room in rooms:
            if 'gold' in room:
                YuanZhiSuJinFuChanWu_bonus=3*TradeRoomNum*X['ThronsTheLodestar'][room]
                YuanZhiSuJinFuChanWu_dir[room]=YuanZhiSuJinFuChanWu_bonus
                E[room]+=YuanZhiSuJinFuChanWu_bonus
    #大就是好：泡泡
    for room in rooms:
        if 'manufacture' in room:
            model.AddAtMostOne([get_var('Bubble',room),get_var('Vermail',room)])
    if people_dir['Bubble']['elite']==True:
        for room in rooms:
            if 'manufacture' in room:
                DaJiuShiHao_bonus=model.NewIntVar(0,1000,f'bubble_bonus_{room}')
                extra_gt_16=0
                for op in C_more_than_16_ops:
                    extra_gt_16+=2*get_var(op,room)*C_more_than_16_ops[op]
                model.Add(DaJiuShiHao_bonus==(C[room]-54)+extra_gt_16).OnlyEnforceIf(X['Bubble'][room])
                model.Add(DaJiuShiHao_bonus==0).OnlyEnforceIf(X['Bubble'][room].Not())
                E[room]+=DaJiuShiHao_bonus
    #回收利用：红云
    if people_dir['Vermail']['elite']==True:
        for room in rooms:
            if 'manufacture' in room:
                HuiShouLiYong_bonus=model.NewIntVar(0,200,f'HuiShouLiYong_bonus_{room}')
                model.Add(HuiShouLiYong_bonus==2*C[room]-108).OnlyEnforceIf(X['Vermail'][room])
                model.Add(HuiShouLiYong_bonus==0).OnlyEnforceIf(X['Vermail'][room].Not())
                E[room]+=HuiShouLiYong_bonus
    #招商引资：琳琅诗怀雅
    if people_dir['SwireTheElegantWit']['elite']==True:
        for room in rooms:
            if 'trade' in room:
                Swire_cap_diff=model.NewIntVar(-100,1000,f'Swire_cap_diff_{room}')
                model.Add(Swire_cap_diff==C[room]-10)
                Swire_cap_gain=model.NewIntVar(0,1000,f'Swire_cap_gain_{room}')
                model.AddMaxEquality(Swire_cap_gain,[0,Swire_cap_diff])
                Swire_bonus=model.NewIntVar(0,4000,f'Swire_bonus_{room}')
                model.Add(Swire_bonus==4*Swire_cap_gain).OnlyEnforceIf(X['SwireTheElegantWit'][room])
                model.Add(Swire_bonus==0).OnlyEnforceIf(X['SwireTheElegantWit'][room].Not())
                E_temp_Swire=model.NewIntVar(0,5000,f'E_temp_Swire_{room}')
                model.Add(E_temp_Swire==E[room]+Swire_bonus)
                E[room]=E_temp_Swire
    #冠军风采：锏
    if people_dir['Degenbrecher']['elite']==True:
        for room in rooms:
            if 'trade' in room:
                Degen_cap_diff=model.NewIntVar(-100,1000,f'Degen_cap_diff_{room}')
                model.Add(Degen_cap_diff==C[room]-10)
                Degen_cap_gain=model.NewIntVar(0,1000,f'Degen_cap_gain_{room}')
                model.AddMaxEquality(Degen_cap_gain,[0,Degen_cap_diff])
                Degen_q=model.NewIntVar(0,200,f'Degen_q_{room}')
                model.AddDivisionEquality(Degen_q,Degen_cap_gain,5)
                Degen_raw=model.NewIntVar(0,5000,f'Degen_raw_{room}')
                model.Add(Degen_raw==25*Degen_q)
                Degen_capped=model.NewIntVar(0,100,f'Degen_capped_{room}')
                model.AddMinEquality(Degen_capped,[Degen_raw,100])
                Degen_bonus=model.NewIntVar(0,100,f'Degen_bonus_{room}')
                model.Add(Degen_bonus==Degen_capped).OnlyEnforceIf(X['Degenbrecher'][room])
                model.Add(Degen_bonus==0).OnlyEnforceIf(X['Degenbrecher'][room].Not())
                E_temp_Degen=model.NewIntVar(0,5000,f'E_temp_Degen_{room}')
                model.Add(E_temp_Degen==E[room]+Degen_bonus)
                E[room]=E_temp_Degen
    #天道酬勤αβ：雪雉
    if people_dir['Snowsant']['owned']==True:
        snowsant_cap=35 if people_dir['Snowsant']['elite']==True else 25
        for room in rooms:
            if 'trade' in room:
                Snowsant_diff=model.NewIntVar(-500,1500,f'Snowsant_diff_{room}')
                model.Add(Snowsant_diff==E[room]-100)
                Snowsant_nn=model.NewIntVar(0,1500,f'Snowsant_nn_{room}')
                model.AddMaxEquality(Snowsant_nn,[0,Snowsant_diff])
                Snowsant_q=model.NewIntVar(0,300,f'Snowsant_q_{room}')
                model.AddDivisionEquality(Snowsant_q,Snowsant_nn,5)
                Snowsant_calc=model.NewIntVar(0,1500,f'Snowsant_calc_{room}')
                model.Add(Snowsant_calc==5*Snowsant_q)
                Snowsant_capped=model.NewIntVar(0,snowsant_cap,f'Snowsant_capped_{room}')
                model.AddMinEquality(Snowsant_capped,[Snowsant_calc,snowsant_cap])
                Snowsant_bonus=model.NewIntVar(0,snowsant_cap,f'Snowsant_bonus_{room}')
                model.Add(Snowsant_bonus==Snowsant_capped).OnlyEnforceIf(X['Snowsant'][room])
                model.Add(Snowsant_bonus==0).OnlyEnforceIf(X['Snowsant'][room].Not())
                E_temp_Snowsant=model.NewIntVar(0,5000,f'E_temp_Snowsant_{room}')
                model.Add(E_temp_Snowsant==E[room]+Snowsant_bonus)
                E[room]=E_temp_Snowsant
    #低语：巫恋
    if people_dir['Shamare']['elite']==True:
        for room in rooms:
            if 'trade' in room:
                Z_DiYu=model.NewIntVar(-100,2000,f'Z_DiYu_{room}')
                model.Add(Z_DiYu==E[room]-100)
                Z_DiYu_num=0
                for op in people:
                    Z_DiYu_num+=get_var(op,room)
                Z_DiYu_bonus=model.NewIntVar(-2000,2000,f'Z_DiYu_bonus_{room}')
                model.Add(Z_DiYu_bonus==45*(Z_DiYu_num-1)-Z_DiYu).OnlyEnforceIf(X['Shamare'][room])
                model.Add(Z_DiYu_bonus==0).OnlyEnforceIf(X['Shamare'][room].Not())
                E[room]+=Z_DiYu_bonus
    #仿生海龙（根据设施数量提供加成）：温蒂
    FangShengHaiLong_dir={}
    for room in rooms:
        FangShengHaiLong_dir[room]=0
    if people_dir['Weedy']['elite']==True:
        for room in rooms:
            if 'manufacture' in room:
                Normal_Buffs_Total=E[room]-100-ZaiShengNengYuan_dir[room]-YuanZhiSuJinFuChanWu_dir[room]
                Z_FangShengHaiLong=model.NewIntVar(0,2000,f'Z_FangShengHaiLong_{room}')
                model.Add(Z_FangShengHaiLong==Normal_Buffs_Total).OnlyEnforceIf(X['Weedy'][room])
                model.Add(Z_FangShengHaiLong==0).OnlyEnforceIf(X['Weedy'][room].Not())
                FangShengHaiLong_bonus=model.NewIntVar(0,75,f'FangShengHaiLong_Bonus_{room}')
                model.AddMultiplicationEquality(FangShengHaiLong_bonus,[15*ElectricRoomNum,X['Weedy'][room]])
                FangShengHaiLong_dir[room]=FangShengHaiLong_bonus
                E[room]-=Z_FangShengHaiLong
                E[room]+=FangShengHaiLong_bonus
    #自动化α（根据设施数量提供加成）：森蚺、掠风、异客
    ZiDongHua_Alpha_dir={}
    for room in rooms:
        ZiDongHua_Alpha_dir[room]=0
    ZiDongHua_Alpha_ops={'Eunectes':0,'Passenger':1,'Windflit':1}
    for room in rooms:
        if 'manufacture' in room:
            for op in ZiDongHua_Alpha_ops:
                if op_has_skill(ZiDongHua_Alpha_ops,op):
                    Normal_Buffs_Total_ZiDongHua_Alpha = E[room]-100-ZaiShengNengYuan_dir[room]-YuanZhiSuJinFuChanWu_dir[room]-FangShengHaiLong_dir[room]
                    Z_ZiDongHua_Alpha=model.NewIntVar(0,2000,f'Z_ZiDongHua_Alpha_{room}')
                    model.Add(Z_ZiDongHua_Alpha==Normal_Buffs_Total_ZiDongHua_Alpha).OnlyEnforceIf(X[op][room])
                    model.Add(Z_ZiDongHua_Alpha==0).OnlyEnforceIf(X[op][room].Not())
                    ZiDongHua_Alpha_bonus=model.NewIntVar(0,75,f'ZiDongHua_Alpha_bonus_{room}')
                    model.AddMultiplicationEquality(ZiDongHua_Alpha_bonus,[5*ElectricRoomNum,X[op][room]])
                    ZiDongHua_Alpha_dir[room]+=ZiDongHua_Alpha_bonus
                    E[room]-=Z_ZiDongHua_Alpha
                    E[room]+=ZiDongHua_Alpha_bonus
    #自动化β（根据设施数量提供加成）：森蚺、温蒂
    ZiDongHua_Beta_dir={}
    for room in rooms:
        ZiDongHua_Beta_dir[room]=0
    ZiDongHua_Beta_ops={'Weedy':0,'Eunectes':1}
    for room in rooms:
        if 'manufacture' in room:
            for op in ZiDongHua_Beta_ops:
                if op_has_skill(ZiDongHua_Beta_ops,op):
                    Normal_Buffs_Total_ZiDongHua_Beta=E[room]-100-ZaiShengNengYuan_dir[room]-YuanZhiSuJinFuChanWu_dir[room]-FangShengHaiLong_dir[room]-ZiDongHua_Alpha_dir[room]
                    Z_ZiDongHua_Beta=model.NewIntVar(0,2000,f'Z_ZiDongHua_Beta_{room}')
                    model.Add(Z_ZiDongHua_Beta==Normal_Buffs_Total_ZiDongHua_Beta).OnlyEnforceIf(X[op][room])
                    model.Add(Z_ZiDongHua_Beta==0).OnlyEnforceIf(X[op][room].Not())
                    ZiDongHua_Beta_bonus=model.NewIntVar(0,75,f'ZiDongHua_Beta_bonus_{room}')
                    model.AddMultiplicationEquality(ZiDongHua_Beta_bonus,[10*ElectricRoomNum,X[op][room]])
                    ZiDongHua_Beta_dir[room]+=ZiDongHua_Beta_bonus
                    E[room]-=Z_ZiDongHua_Beta
                    E[room]+=ZiDongHua_Beta_bonus
    #科学改造：冬时
    if people_dir['Снегурочка']['owned']==True and people_dir['Снегурочка']['elite']==False:
        for room in rooms:
            if 'manufacture' in room:
                DongShi_count=0
                for op in owned_people:
                    DongShi_count+=X[op][room]
                Normal_bonus=E[room]-100-ZaiShengNengYuan_dir[room]-FangShengHaiLong_dir[room]-YuanZhiSuJinFuChanWu_dir[room]-ZiDongHua_Beta_dir[room]-ZiDongHua_Alpha_dir[room]
                Z_LiuChengYouHua=model.NewIntVar(0,2000,f'Z_LiuChengYouHua_{room}')
                model.Add(Z_LiuChengYouHua==Normal_bonus).OnlyEnforceIf(X['Снегурочка'][room])
                model.Add(Z_LiuChengYouHua==0).OnlyEnforceIf(X['Снегурочка'][room].Not())
                E[room]-=Z_LiuChengYouHua
                C[room]+=5*X['Снегурочка'][room]
    # 配合意识：槐琥
    if people_dir['WaaiFu']['elite'] == True:
        for room in rooms:
            if 'manufacture' in room:
                # 1. 提取设施技能的变量。使用 .get(room, 0) 是为了防止部分房间没有这些属性而报错
                zsn_var = ZaiShengNengYuan_dir.get(room, 0)
                fshl_var = FangShengHaiLong_dir.get(room, 0)
                yz_var = YuanZhiSuJinFuChanWu_dir.get(room, 0)
                zdhb_var=ZiDongHua_Beta_dir.get(room, 0)
                zdha_var=ZiDongHua_Alpha_dir.get(room, 0)
                # 2. 计算“其他干员及设施提供的有效加成总量”
                # 注意：E[room] 里包含了基础的 100%，我们需要减去它来获得“纯加成”
                Target_Bonus_Var = model.NewIntVar(-500, 1500, f'WaaiFu_Target_Bonus_{room}')
                model.Add(Target_Bonus_Var == E[room] - 100 - zsn_var - fshl_var - yz_var-zdhb_var-zdha_var)
                # 3. 过滤负数效率（如果房间里塞满减效率的干员，总加成可能是负数，这会导致除法报错或逻辑混乱）
                # 这里强制把负数抹平为 0
                NN_Target = model.NewIntVar(0, 1500, f'WaaiFu_NN_Target_{room}')
                model.AddMaxEquality(NN_Target, [0, Target_Bonus_Var])
                # 4. 计算 5% 的倍数 (向下取整，模拟游戏里的除以5)
                Quotient = model.NewIntVar(0, 300, f'WaaiFu_Quotient_{room}')
                model.AddDivisionEquality(Quotient, NN_Target, 5)
                # 计算理论获得的加成
                Calculated_Bonus = model.NewIntVar(0, 1500, f'WaaiFu_Calculated_{room}')
                model.Add(Calculated_Bonus == Quotient * 5)
                # 5. 限制最高加成为 40 (模拟游戏里的封顶)
                Capped_Bonus = model.NewIntVar(0, 40, f'WaaiFu_Capped_{room}')
                model.AddMinEquality(Capped_Bonus, [Calculated_Bonus, 40])
                # 6. 绑定到槐琥是否在房间
                WaaiFu_Actual_Bonus = model.NewIntVar(0, 40, f'WaaiFu_Actual_Bonus_{room}')
                model.Add(WaaiFu_Actual_Bonus == Capped_Bonus).OnlyEnforceIf(X['WaaiFu'][room])
                model.Add(WaaiFu_Actual_Bonus == 0).OnlyEnforceIf(X['WaaiFu'][room].Not())
                # 7. 安全转移并更新 E[room]
                E_temp_WaaiFu = model.NewIntVar(0, 5000, f'E_temp_WaaiFu_{room}')
                model.Add(E_temp_WaaiFu == E[room] + WaaiFu_Actual_Bonus)
                # 更新字典（只修改指针，不修改底层对象，完美防污染）
                E[room] = E_temp_WaaiFu
    #流程优化：冬时
    if people_dir['Снегурочка']['elite']==True:
        for room in rooms:
            if 'manufacture' in room:
                DongShi_count=0
                for op in owned_people:
                    DongShi_count+=X[op][room]
                LiuChengYouHua_bonus=model.NewIntVar(0,30,f'LiuChengYouHua_bonus_{room}')
                model.Add(LiuChengYouHua_bonus==10*DongShi_count).OnlyEnforceIf(X['Снегурочка'][room])
                model.Add(LiuChengYouHua_bonus==0).OnlyEnforceIf(X['Снегурочка'][room].Not())
                Normal_bonus=E[room]-100-ZaiShengNengYuan_dir[room]-FangShengHaiLong_dir[room]-YuanZhiSuJinFuChanWu_dir[room]-ZiDongHua_Beta_dir[room]-ZiDongHua_Alpha_dir[room]
                Z_LiuChengYouHua=model.NewIntVar(0,2000,f'Z_LiuChengYouHua_{room}')
                model.Add(Z_LiuChengYouHua==Normal_bonus).OnlyEnforceIf(X['Снегурочка'][room])
                model.Add(Z_LiuChengYouHua==0).OnlyEnforceIf(X['Снегурочка'][room].Not())
                E[room]-=Z_LiuChengYouHua
                E[room]+=LiuChengYouHua_bonus
                C[room]+=5*X['Снегурочка'][room]
    ##独立乘区技能
    #裁缝αβ/手工艺品αβ/鉴定师/懂行（与可露希尔特别订单、U-Official天真的谈判者统一结算订单池倍率）
    Tailor_Alpha_ops={'Shamare':2,'Jacinta':2,'Paprika':0,'Kafka':0,'Diamante':0,'Bibeak':0,'Mitm':2,'Bena':1}
    Tailor_Beta_ops={'Paprika':1,'Kafka':1,'Diamante':1,'Bibeak':1}
    Tailor_ops=list(dict.fromkeys(list(Tailor_Alpha_ops.keys())+list(Tailor_Beta_ops.keys())))
    Tailor_States={}
    for room in rooms:
        if 'trade' in room:
            Tailor_States[room]={}
            #统计房间内α与β干员数目
            alpha_count=0
            for op in Tailor_Alpha_ops:
                if op_has_skill(Tailor_Alpha_ops,op):
                    alpha_count+=get_var(op,room)
            beta_count=0
            for op in Tailor_Beta_ops:
                if op_has_skill(Tailor_Beta_ops,op):
                    beta_count+=get_var(op,room)
            #划分全部5种互斥组合状态
            b_none=model.NewBoolVar(f'b_none_{room}')
            b_one_a=model.NewBoolVar(f'b_one_a_{room}')#单α
            b_two_a=model.NewBoolVar(f'b_two_a_{room}')#双α
            b_only_b=model.NewBoolVar(f'b_only_b_{room}')#单β
            b_both=model.NewBoolVar(f'b_both_{room}')#α+β
            Tailor_States[room]['none']=b_none
            Tailor_States[room]['one_a']=b_one_a
            Tailor_States[room]['two_a']=b_two_a
            Tailor_States[room]['only_b']=b_only_b
            Tailor_States[room]['both']=b_both
            model.AddExactlyOne([b_none, b_one_a, b_two_a, b_only_b, b_both])
            #将组合状态与人数绑定
            #a=0,b=0
            model.Add(alpha_count==0).OnlyEnforceIf(b_none)
            model.Add(beta_count==0).OnlyEnforceIf(b_none)
            #a=1,b=0
            model.Add(alpha_count==1).OnlyEnforceIf(b_one_a)
            model.Add(beta_count==0).OnlyEnforceIf(b_one_a)
            #a>=2,b=0
            model.Add(alpha_count>=2).OnlyEnforceIf(b_two_a)
            model.Add(beta_count==0).OnlyEnforceIf(b_two_a)
            #a=0,b>=1
            model.Add(alpha_count==0).OnlyEnforceIf(b_only_b)
            model.Add(beta_count>=1).OnlyEnforceIf(b_only_b)
            #a>=1, b>=1
            model.Add(alpha_count>=1).OnlyEnforceIf(b_both)
            model.Add(beta_count>=1).OnlyEnforceIf(b_both)
            #赋予期望倍率(万分比)
            Z_Tailor_Ratio = model.NewIntVar(10000,10131,f'Z_Tailor_Ratio_{room}')
            model.Add(Z_Tailor_Ratio==10000).OnlyEnforceIf(b_none)
            model.Add(Z_Tailor_Ratio==10082).OnlyEnforceIf(b_one_a)
            model.Add(Z_Tailor_Ratio==10098).OnlyEnforceIf(b_two_a)
            model.Add(Z_Tailor_Ratio==10127).OnlyEnforceIf(b_only_b)
            model.Add(Z_Tailor_Ratio==10131).OnlyEnforceIf(b_both)
            #特殊订单池替换干员（可露希尔、U-Official、佩佩精二、但书）之间互斥
            pool_override_vars=[]
            if people_dir['Closure']['elite']==True:
                pool_override_vars.append(X['Closure'][room])
            if people_dir['UOfficial']['owned']==True:
                pool_override_vars.append(X['UOfficial'][room])
            if people_dir['Pepe']['elite']==True:
                pool_override_vars.append(X['Pepe'][room])
            if people_dir['Proviso']['owned']==True:
                pool_override_vars.append(X['Proviso'][room])
            if len(pool_override_vars)>1:
                model.AddAtMostOne(pool_override_vars)
            #可露希尔（特别订单 1200/144 vs 1450/203.4 -> 11690）与 U-Official（固定2赤金 1000/144 -> 9741）
            Z_Order_Ratio=model.NewIntVar(9741,11690,f'Z_Order_Ratio_{room}')
            non_tailor_pool=[]
            if people_dir['Closure']['elite']==True:
                model.Add(Z_Order_Ratio==11690).OnlyEnforceIf(X['Closure'][room])
                non_tailor_pool.append(X['Closure'][room])
            if people_dir['UOfficial']['owned']==True:
                model.Add(Z_Order_Ratio==9741).OnlyEnforceIf(X['UOfficial'][room])
                non_tailor_pool.append(X['UOfficial'][room])
            if non_tailor_pool:
                is_normal_pool=model.NewBoolVar(f'is_normal_pool_{room}')
                model.Add(sum(non_tailor_pool)==0).OnlyEnforceIf(is_normal_pool)
                model.Add(sum(non_tailor_pool)>=1).OnlyEnforceIf(is_normal_pool.Not())
                model.Add(Z_Order_Ratio==Z_Tailor_Ratio).OnlyEnforceIf(is_normal_pool)
            else:
                model.Add(Z_Order_Ratio==Z_Tailor_Ratio)
            #乘法计算实际效率
            E_current=model.NewIntVar(0,5000,f'E_current_{room}')
            model.Add(E_current==E[room])
            Z_E_mult_temp=model.NewIntVar(0,100000000,f'Z_E_mult_temp_{room}')
            model.AddMultiplicationEquality(Z_E_mult_temp,[E_current,Z_Order_Ratio])
            E_final_var=model.NewIntVar(0, 10000, f'E_final_var_{room}')
            model.AddDivisionEquality(E_final_var,Z_E_mult_temp, 10000)
            E[room]=E_final_var
    #投资αβ：龙舌兰
    if people_dir['Tequila']['owned']==True and people_dir['Tequila']['elite']==False:
        for room in rooms:
            if 'trade' in room:
                if people_dir['Closure']['elite']==True:
                    model.Add(X['Closure'][room]+X['Tequila'][room]<=1)
                if people_dir['UOfficial']['owned']==True:
                    model.Add(X['UOfficial'][room]+X['Tequila'][room]<=1)
                if people_dir['Pepe']['elite']==True:
                    model.Add(X['Pepe'][room]+X['Tequila'][room]<=1)
                tequila_present=X['Tequila'][room]
                b_none=Tailor_States[room]['none']
                b_one_a=Tailor_States[room]['one_a']
                b_two_a=Tailor_States[room]['two_a']
                b_only_b=Tailor_States[room]['only_b']
                b_both=Tailor_States[room]['both']
                Z_Tequila_Ratio=model.NewIntVar(345,1063,f'Z_Tequila_Ratio_{room}')
                model.Add(Z_Tequila_Ratio==345).OnlyEnforceIf(b_none)
                model.Add(Z_Tequila_Ratio==780).OnlyEnforceIf(b_one_a)
                model.Add(Z_Tequila_Ratio==887).OnlyEnforceIf(b_two_a)
                model.Add(Z_Tequila_Ratio==1038).OnlyEnforceIf(b_only_b)
                model.Add(Z_Tequila_Ratio==1063).OnlyEnforceIf(b_both)
                Z_Tequila_Active_Ratio=model.NewIntVar(0,1063,f'Z_Tequila_Active_Ratio_{room}')
                model.AddMultiplicationEquality(Z_Tequila_Active_Ratio,[tequila_present,Z_Tequila_Ratio])
                E_before_tequila=model.NewIntVar(0,5000,f'E_before_tequila_{room}')
                model.Add(E_before_tequila==E[room])
                Z_Tq_mult_temp=model.NewIntVar(0,50000000,f'Z_Tq_mult_temp_{room}')
                model.AddMultiplicationEquality(Z_Tq_mult_temp,[E_before_tequila,Z_Tequila_Active_Ratio])
                E_tequila_bonus=model.NewIntVar(0,5000,f'E_tequila_bonus_{room}')
                model.AddDivisionEquality(E_tequila_bonus,Z_Tq_mult_temp,10000)
                E_after_tequila=model.NewIntVar(0,10000,f'E_after_tequila_{room}')
                model.Add(E_after_tequila==E_before_tequila+E_tequila_bonus)
                E[room]=E_after_tequila
    elif people_dir['Tequila']['elite']==True:
        for room in rooms:
            if 'trade' in room:
                if people_dir['Closure']['elite']==True:
                    model.Add(X['Closure'][room]+X['Tequila'][room]<=1)
                if people_dir['UOfficial']['owned']==True:
                    model.Add(X['UOfficial'][room]+X['Tequila'][room]<=1)
                if people_dir['Pepe']['elite']==True:
                    model.Add(X['Pepe'][room]+X['Tequila'][room]<=1)
                tequila_present=X['Tequila'][room]
                b_none=Tailor_States[room]['none']
                b_one_a=Tailor_States[room]['one_a']
                b_two_a=Tailor_States[room]['two_a']
                b_only_b=Tailor_States[room]['only_b']
                b_both=Tailor_States[room]['both']
                Z_Tequila_Ratio=model.NewIntVar(690,2125,f'Z_Tequila_Ratio_{room}')
                model.Add(Z_Tequila_Ratio==690).OnlyEnforceIf(b_none)
                model.Add(Z_Tequila_Ratio==1560).OnlyEnforceIf(b_one_a)
                model.Add(Z_Tequila_Ratio==1774).OnlyEnforceIf(b_two_a)
                model.Add(Z_Tequila_Ratio==2076).OnlyEnforceIf(b_only_b)
                model.Add(Z_Tequila_Ratio==2125).OnlyEnforceIf(b_both)
                Z_Tequila_Active_Ratio=model.NewIntVar(0,2125,f'Z_Tequila_Active_Ratio_{room}')
                model.AddMultiplicationEquality(Z_Tequila_Active_Ratio,[tequila_present,Z_Tequila_Ratio])
                E_before_tequila=model.NewIntVar(0,5000,f'E_before_tequila_{room}')
                model.Add(E_before_tequila==E[room])
                Z_Tq_mult_temp=model.NewIntVar(0,50000000,f'Z_Tq_mult_temp_{room}')
                model.AddMultiplicationEquality(Z_Tq_mult_temp,[E_before_tequila,Z_Tequila_Active_Ratio])
                E_tequila_bonus=model.NewIntVar(0,5000,f'E_tequila_bonus_{room}')
                model.AddDivisionEquality(E_tequila_bonus,Z_Tq_mult_temp,10000)
                E_after_tequila=model.NewIntVar(0,10000,f'E_after_tequila_{room}')
                #避免潜在的耦合
                model.Add(E_after_tequila==E_before_tequila+E_tequila_bonus)
                E[room]=E_after_tequila
                C[room]+=4*tequila_present
    #合同法、违约索赔αβ：但书
    if people_dir['Proviso']['owned']==True and people_dir['Proviso']['elite']==False:
        for room in rooms:
            if 'trade' in room:
                for op in Tailor_ops:
                    if (op in Tailor_Alpha_ops and op_has_skill(Tailor_Alpha_ops,op)) or (op in Tailor_Beta_ops and op_has_skill(Tailor_Beta_ops,op)):
                        model.Add(get_var(op,room)+X['Proviso'][room]<=1)
                model.Add(get_var('Tequila',room)+X['Proviso'][room]<=1)
                Z_Proviso_Extra=model.NewIntVar(0,500,f'Z_Proviso_Extra_{room}')
                Current_E_Var=model.NewIntVar(-50,1000,f'Current_E_Var_{room}')
                model.Add(Current_E_Var==E[room])
                Temp_Gain=model.NewIntVar(-50,500,f'Temp_Gain_{room}')
                model.AddDivisionEquality(Temp_Gain,8*Current_E_Var,29)
                model.Add(Z_Proviso_Extra==0).OnlyEnforceIf(X['Proviso'][room].Not())
                model.Add(Z_Proviso_Extra==Temp_Gain).OnlyEnforceIf(X['Proviso'][room])
                E_temp_Proviso=model.NewIntVar(0, 5000, f'E_temp_{room}')
                model.Add(E_temp_Proviso==E[room]+Z_Proviso_Extra)
                E[room]=E_temp_Proviso
    elif people_dir['Proviso']['elite']==True:
        for room in rooms:
            if 'trade' in room:
                for op in Tailor_ops:
                    if (op in Tailor_Alpha_ops and op_has_skill(Tailor_Alpha_ops,op)) or (op in Tailor_Beta_ops and op_has_skill(Tailor_Beta_ops,op)):
                        model.Add(get_var(op,room)+X['Proviso'][room]<=1)
                model.Add(get_var('Tequila',room)+X['Proviso'][room]<=1)
                Z_Proviso_Extra=model.NewIntVar(0,500,f'Z_Proviso_Extra_{room}')
                Current_E_Var=model.NewIntVar(-50,1000,f'Current_E_Var_{room}')
                model.Add(Current_E_Var==E[room])
                Temp_Gain=model.NewIntVar(-50,500,f'Temp_Gain_{room}')
                model.AddDivisionEquality(Temp_Gain,16*Current_E_Var,29)
                model.Add(Z_Proviso_Extra==0).OnlyEnforceIf(X['Proviso'][room].Not())
                model.Add(Z_Proviso_Extra==Temp_Gain).OnlyEnforceIf(X['Proviso'][room])
                #目前已知：如果下面的代码直接修改E而不是通过中间变量修改会导致trade_rooms_0被污染成全局效率，主要因为列表的原地修改，因此强烈建议不要修改下面的三行代码
                E_temp_Proviso=model.NewIntVar(0, 5000, f'E_temp_{room}')
                model.Add(E_temp_Proviso==E[room]+Z_Proviso_Extra)
                E[room]=E_temp_Proviso
    #慧眼独到（固定4.5h/1000龙门币，等效效率52%，不受任何订单获取效率影响）：佩佩
    if people_dir['Pepe']['elite']==True:
        for room in rooms:
            if 'trade' in room:
                E_after_pepe=model.NewIntVar(0,10000,f'E_after_pepe_{room}')
                model.Add(E_after_pepe==52).OnlyEnforceIf(X['Pepe'][room])
                model.Add(E_after_pepe==E[room]).OnlyEnforceIf(X['Pepe'][room].Not())
                E[room]=E_after_pepe
    final_E = {}
    final_C = {}
    for room in rooms:
        final_E[room] = model.NewIntVar(0, 5000, f'final_E_{room}')
        model.Add(final_E[room] == E[room])
        final_C[room] = model.NewIntVar(0, 1000, f'final_C_{room}')
        model.Add(final_C[room] == C[room])
    #==========目标函数==========
    # 计算全局总效率和总容量
    WEIGHT = 10000
    total_E = sum(final_E[room] for room in rooms)
    total_C = sum(final_C[room] for room in rooms)
    model.Maximize(total_E * WEIGHT + total_C)
    print("total_E expr:", total_E)
    print("trade_rooms_0 E expr:", E['trade_rooms_0'])
    print("trade_rooms_1 E expr:", E['trade_rooms_1'])
    # ========== 求解与结果输出 ==========
    solver=cp_model.CpSolver()
    # 将所有的变量、目标函数、约束条件导出为易读格式写入文件
    with open("output/arknights_model_constraints.txt", "w", encoding="utf-8") as f:
        f.write(str(model.Proto()))
    print("模型约束已导出到 arknights_model_constraints.txt")
    #排版打印函数
    def process_and_print_solution(solver, shift_name):
        # 解析真实的总效率和总容量（除以权重/取余）
        obj_val = solver.ObjectiveValue()
        real_total_E=int(obj_val//WEIGHT)
        real_total_C=int(obj_val%WEIGHT)
        print(f"=== 【{shift_name}】求解成功 ===")
        print(f"全局总效率: {real_total_E}% | 全局总容量: {real_total_C}")
        print("-"*30)
        used_operators=[]#记录这班用了哪些干员
        for room in rooms:
            room_eff = solver.Value(final_E[room])
            room_cap = solver.Value(final_C[room])
            print(f"房间: {room}")
            print(f"当前效率: {room_eff}% | 订单容量: {room_cap}")
            assigned_ops=[]
            for op in owned_people:
                if solver.Value(X[op][room]) == 1:
                    assigned_ops.append(op)
                    if 'dorm' not in room:
                        used_operators.append(op)#记录工作位干员供排下一班用（宿舍挂件不占用下一班工作位）
            print(f"入驻干员: {', '.join(assigned_ops) if assigned_ops else '无人入驻'}")
            print("-"*30)
        return used_operators
    #求解第一班
    status=solver.Solve(model)
    if status==cp_model.OPTIMAL:
        print(solver.StatusName(status))
        #打印主班
        shift1_ops=process_and_print_solution(solver,"主班最优解")
        #求解第二班
        for op in shift1_ops:
            for room in rooms:
                model.Add(X[op][room]==0)
        print("\n正在计算不含主班干员的最优换班方案...\n")
        status_shift2=solver.Solve(model)
        if status_shift2==cp_model.OPTIMAL:
            shift2_ops=process_and_print_solution(solver, "换班次优解")
        else:
            print("求解失败：剩余干员无法满足基建最低运作要求。")
    else:
        print("求解失败：没有找到可行解（请检查约束是否冲突）。")
