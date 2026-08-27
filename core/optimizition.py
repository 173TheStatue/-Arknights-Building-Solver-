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
    TradeRoomNum=0
    for room in rooms:
        if 'trade' in room:
            TradeRoomNum+=1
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
    Robot_ops=['Confess47','GALLUS2','Lancet2','THRMEX','Castle3','Friston3','JusticeKnight']
    C_more_than_16_ops={}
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
        E[room]=100
    #房间容量
    C={}
    for room in rooms:
        if 'trade' in room:
            C[room]=10
        if 'manufacture' in room:
            C[room]=54
        if 'electric' in room:
            C[room]=0

    #==========约束方程==========
    ###全局约束###
    for person in owned_people:
        model.AddAtMostOne(X[person][room] for room in rooms)
    for room in rooms:
        if 'electric' in room:
            model.Add(sum(X[person][room] for person in owned_people)<=1)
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
    Ulpianus_working=model.NewBoolVar(f'Ulpianus_working_{room}')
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
                model.Add(Z_Kichisei_bonus==10*(total_ops_in_room-1)).OnlyEnforceIf(X['Kichisei'][room])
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
    Shade_Country_Hunting_Team_num=0
    for room in rooms:
        if 'trade' in room:
            for op in Shade_Country_Hunting_Team_ops:
                Shade_Country_Hunting_Team_num+=get_var(op,room)
    if people_dir['VioletMizutsuneOrchid']['elite']==True:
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
    #家族经营β：贝洛内
    Vigil_is_working=model.NewBoolVar('Vigil_is_working')
    Vigil_working_expr=0
    for room in rooms:
        Vigil_working_expr+=X['Vigil'][room]
    model.Add(Vigil_is_working==Vigil_working_expr)
    if people_dir['Bellone']['elite']==True:
        for room in rooms:
            if 'trade' in room:
                E[room]+=30*X['Bellone'][room]
                Bellone_workingVigil=model.NewBoolVar(f'Bellone_workingVigil_{room}')
                model.AddMultiplicationEquality(Bellone_workingVigil,[X['Bellone'][room],Vigil_is_working])
                E[room]+=10*Bellone_workingVigil
    #未偿还的债务：贝洛内
    if people_dir['Bellone']['owned']==True:
        for room in rooms:
            if 'trade' in room:
                Bellone_Vigil=model.NewBoolVar(f'Bellone_Vigil_{room}')
                model.AddMultiplicationEquality(Bellone_Vigil,[X['Bellone'][room],get_var('Vigil',room)])
                C[room]+=2*Bellone_Vigil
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
                if 'gold' in room:
                    MissChristine_Tragodia=model.NewBoolVar(f'MissChristine_Tragodia_{room}')
                    model.AddMultiplicationEquality(MissChristine_Tragodia,[X['MissChristine'][room],X['Tragodia'][room]])
                    E[room]+=30*MissChristine_Tragodia
    #机械精通（暂略）

    #搭把手：阿兰娜（精二）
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
    #虔信：雪猎（精零）
    if people_dir['SnowHunter']['owned']==True and people_dir['SnowHunter']['elite']==False:
        for room in rooms:
            if 'manufacture' in room:
                E[room]+=20*X['SnowHunter'][room]
    elif people_dir['SnowHunter']['elite']==True:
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
                E[room]+=5*X['Volcan'][room]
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
    #金属工艺α：夜烟、斑点、引星棘刺、温米、苍苔
    JinShuGongYi_Alpha_ops={'Haze':2,'Spot':1,'ThronsTheLodestar':2,'Warmy':1,'Bryophyta':2}
    for room in rooms:
        if 'gold' in room:
            for op in JinShuGongYi_Alpha_ops:
                if op_has_skill(JinShuGongYi_Alpha_ops,op):
                    E[room]+=30*X[op][room]
    #金属工艺β：砾
    JinShuGongYi_Beta_ops={'Gravel':1}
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
    # 巡线框架：承曦格雷伊（精零）
    # 无人机上限暂时按照235计算
    if people_dir['GreyyTheLightningbearer']['owned']==True:
        for room in rooms:
            if 'electric' in room:
                E[room]+=23*X['GreyyTheLightningbearer'][room]
    # 晨曦：承曦格雷伊（精二）
    Robots_in_electricroom_num=0
    for room in rooms:
        if 'electric' in room:
            for op in Robot_ops:
                Robots_in_electricroom_num+=get_var(op,room)
    if people_dir['GreyyTheLightningbearer']['elite']==True:
        for room in rooms:
            if 'electric' in room:
                Z_ChenXi=model.NewBoolVar(f'Z_ChenXi_{room}')
                model.Add(Robots_in_electricroom_num==0).OnlyEnforceIf(Z_ChenXi)
                model.Add(Robots_in_electricroom_num>=1).OnlyEnforceIf(Z_ChenXi.Not())
                Z_Active=model.NewBoolVar(f'Z_Active_{room}')
                model.AddMultiplicationEquality(Z_Active,[Z_ChenXi,X['GreyyTheLightningbearer'][room]])
                ElectricRoomNum+=Z_Active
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
    #脉冲电弧β：雷蛇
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
    if people_dir['Lucilla']['owned']==True:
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
    Laterano_in_electricroom_num=0
    if people_dir['Confess47']['elite']==True:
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
    #技术交流α：空构
    if people_dir['Spuria']['owned']==True and people_dir['Indigo']['elite']==False:
        for room in rooms:
            if 'electric' in room:
                E[room]+=14*X['Spuria'][room]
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
    ##最后加成技能
    #大就是好：泡泡
    for room in rooms:
        if 'manufacture' in room:
            model.AddAtMostOne([X['Bubble'][room],get_var('Vermail',room)])
    for room in rooms:
        if 'manufacture' in room:
            DaJiuShiHao_bonus=model.NewIntVar(0,1000,f'bubble_bonus_{room}')
            extra_gt_16=0
            for op in C_more_than_16_ops:
                extra_gt_16+=2*X[op][room]*C_more_than_16_ops[op]
            model.Add(DaJiuShiHao_bonus==(C[room]-54)+extra_gt_16).OnlyEnforceIf(X['Bubble'][room])
            model.Add(DaJiuShiHao_bonus==0).OnlyEnforceIf(X['Bubble'][room].Not())
            E[room]+=DaJiuShiHao_bonus
    #回收利用：红云
    for room in rooms:
        if 'manufacture' in room:
            HuiShouLiYong_bonus=model.NewIntVar(0,200,f'HuiShouLiYong_bonus_{room}')
            model.Add(HuiShouLiYong_bonus==2*C[room]-108).OnlyEnforceIf(X['Vermail'][room])
            model.Add(HuiShouLiYong_bonus==0).OnlyEnforceIf(X['Vermail'][room].Not())
            E[room]+=HuiShouLiYong_bonus
    #低语：巫恋
    for room in rooms:
        if 'trade' in room:
            Z_DiYu=model.NewIntVar(-100,2000,f'Z_DiYu_{room}')
            model.Add(Z_DiYu==E[room]-100)
            Z_DiYu_num=0
            for op in people:
                Z_DiYu_num+=get_var(op,room)
            Z_DiYu_bonus=model.NewIntVar(0,2000,f'Z_DiYu_bonus_{room}')
            model.Add(Z_DiYu_bonus==45*(Z_DiYu_num-1)-Z_DiYu).OnlyEnforceIf(X['Shamare'][room])
            model.Add(Z_DiYu_bonus==0).OnlyEnforceIf(X['Shamare'][room].Not())
            E[room]+=Z_DiYu_bonus
    #仿生海龙：温蒂（精二）（根据设施数量提供加成）
    FangShengHaiLong_dir={}
    for room in rooms:
        if 'manufacture' in room:
            Normal_Buffs_Total=E[room]-100-ZaiShengNengYuan_dir[room]
            Z_FangShengHaiLong=model.NewIntVar(0,2000,f'Z_FangShengHaiLong_{room}')
            model.Add(Z_FangShengHaiLong==Normal_Buffs_Total).OnlyEnforceIf(X['Weedy'][room])
            model.Add(Z_FangShengHaiLong==0).OnlyEnforceIf(X['Weedy'][room].Not())
            FangShengHaiLong_bonus=model.NewIntVar(0,75,f'FangShengHaiLong_Bonus_{room}')
            model.AddMultiplicationEquality(FangShengHaiLong_bonus,[15*ElectricRoomNum,X['Weedy'][room]])
            FangShengHaiLong_dir[room]=FangShengHaiLong_bonus
            E[room]-=Z_FangShengHaiLong
            E[room]+=FangShengHaiLong_bonus
    #流程优化：冬时
    for room in rooms:
        if 'manufacture' in room:
            DongShi_count=0
            for op in owned_people:
                DongShi_count+=X[op][room]
            LiuChengYouHua_bonus=model.NewIntVar(0,30,f'LiuChengYouHua_bonus_{room}')
            model.Add(LiuChengYouHua_bonus==10*DongShi_count).OnlyEnforceIf(X['Снегурочка'][room])
            model.Add(LiuChengYouHua_bonus==0).OnlyEnforceIf(X['Снегурочка'][room].Not())
            Normal_bonus=E[room]-100-ZaiShengNengYuan_dir[room]-FangShengHaiLong_dir[room]
            Z_LiuChengYouHua=model.NewIntVar(0,2000,f'Z_LiuChengYouHua_{room}')
            model.Add(Z_LiuChengYouHua==Normal_bonus).OnlyEnforceIf(X['Снегурочка'][room])
            model.Add(Z_LiuChengYouHua==0).OnlyEnforceIf(X['Снегурочка'][room].Not())
            E[room]-=Z_LiuChengYouHua
            E[room]+=LiuChengYouHua_bonus
            C[room]+=5*X['Снегурочка'][room]
    ##独立乘区技能
    #裁缝αβ--α：巫恋、嘉辛塔，β：明椒
    Tailor_Alpha_ops = ['Shamare', 'Jacinta']
    Tailor_Beta_ops = ['Paprika']
    Tailor_ops=Tailor_Alpha_ops+Tailor_Beta_ops
    Tailor_States={}
    for room in rooms:
        if 'trade' in room:
            Tailor_States[room]={}
            #统计房间内α与β干员数目
            alpha_count=0
            for op in Tailor_Alpha_ops:
                alpha_count+=get_var(op,room)
            beta_count=0
            for op in Tailor_Beta_ops:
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
            #a=2,b=0
            model.Add(alpha_count==2).OnlyEnforceIf(b_two_a)
            model.Add(beta_count==0).OnlyEnforceIf(b_two_a)
            #a=0,b=1
            model.Add(alpha_count==0).OnlyEnforceIf(b_only_b)
            model.Add(beta_count==1).OnlyEnforceIf(b_only_b)
            #a>=1, b=1
            model.Add(alpha_count>=1).OnlyEnforceIf(b_both)
            model.Add(beta_count==1).OnlyEnforceIf(b_both)
            #赋予期望倍率(万分比)
            Z_Tailor_Ratio = model.NewIntVar(10000,10131,f'Z_Tailor_Ratio_{room}')
            model.Add(Z_Tailor_Ratio==10000).OnlyEnforceIf(b_none)
            model.Add(Z_Tailor_Ratio==10082).OnlyEnforceIf(b_one_a)
            model.Add(Z_Tailor_Ratio==10098).OnlyEnforceIf(b_two_a)
            model.Add(Z_Tailor_Ratio==10127).OnlyEnforceIf(b_only_b)
            model.Add(Z_Tailor_Ratio==10131).OnlyEnforceIf(b_both)
            #乘法计算实际效率
            E_current=model.NewIntVar(0,5000,f'E_current_{room}')
            model.Add(E_current==E[room])
            Z_E_mult_temp=model.NewIntVar(0,50000000,f'Z_E_mult_temp_{room}')
            model.AddMultiplicationEquality(Z_E_mult_temp,[E_current,Z_Tailor_Ratio])
            E_final_var=model.NewIntVar(0, 5000, f'E_final_var_{room}')
            model.AddDivisionEquality(E_final_var,Z_E_mult_temp, 10000)
            E[room]=E_final_var
    #投资β：龙舌兰
    for room in rooms:
        if 'trade' in room:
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
            model.Add(E_after_tequila==E_before_tequila+E_tequila_bonus)
            E[room]=E_after_tequila
            C[room]+=4*tequila_present
    #合同法、违约索赔：但书
    for room in rooms:
        if 'trade' in room:
            for op in Tailor_ops:
                model.Add(X[op][room]+X['Proviso'][room]<=1)
            model.Add(X['Tequila'][room]+X['Proviso'][room]<=1)
            Z_Proviso_Extra=model.NewIntVar(0,500,f'Z_Proviso_Extra_{room}')
            Current_E_Var=model.NewIntVar(-50,1000,f'Current_E_Var_{room}')
            model.Add(Current_E_Var==E[room])
            Temp_Gain=model.NewIntVar(-50,500,f'Temp_Gain_{room}')
            model.AddDivisionEquality(Temp_Gain,16*Current_E_Var,29)
            model.Add(Z_Proviso_Extra==0).OnlyEnforceIf(X['Proviso'][room].Not())
            model.Add(Z_Proviso_Extra==Temp_Gain).OnlyEnforceIf(X['Proviso'][room])
            E[room]+=Z_Proviso_Extra

    #==========求解==========
    # ========== 设定优化目标 ==========
    # 计算全局总效率和总容量
    total_E = sum(E[room] for room in rooms)
    total_C = sum(C[room] for room in rooms)
    WEIGHT = 10000
    model.Maximize(total_E * WEIGHT + total_C)

    # ========== 求解与结果输出 ==========
    solver = cp_model.CpSolver()
    print(model.ModelStats())
    # 将所有的变量、目标函数、约束条件导出为易读格式写入文件
    with open("output/arknights_model_constraints.txt", "w", encoding="utf-8") as f:
        f.write(str(model.Proto()))
    print("模型约束已导出到 arknights_model_constraints.txt")

    # 封装一个打印排班结果和提取干员的函数，方便多次调用
    def process_and_print_solution(solver, shift_name):
        # 解析真实的总效率和总容量（除以权重/取余）
        obj_val = solver.ObjectiveValue()
        real_total_E = int(obj_val // WEIGHT)
        real_total_C = int(obj_val % WEIGHT)

        print(f"=== 【{shift_name}】求解成功 ===")
        print(f"全局总效率: {real_total_E}% | 全局总容量: {real_total_C}")
        print("-" * 30)

        used_operators = []  # 记录这班用了哪些干员

        for room in rooms:
            room_eff = solver.Value(E[room])
            room_cap = solver.Value(C[room])
            print(f"房间: {room}")
            print(f"当前效率: {room_eff}% | 订单容量: {room_cap}")

            assigned_ops = []
            for op in owned_people:
                if solver.Value(X[op][room]) == 1:
                    assigned_ops.append(op)
                    used_operators.append(op)  # 记录下来供排下一班用

            print(f"入驻干员: {', '.join(assigned_ops) if assigned_ops else '无人入驻'}")
            print("-" * 30)

        return used_operators


    # --- 求解第一班（主班） ---
    status = solver.Solve(model)

    if status == cp_model.OPTIMAL or status == cp_model.FEASIBLE:
        print(solver.StatusName(status))
        # 打印主班，并获取主班干员名单
        shift1_ops = process_and_print_solution(solver, "主班最优解")

        # --- 求解第二班（换班） ---
        # 添加新约束：主班中上过班的干员，禁止参与换班
        for op in shift1_ops:
            for room in rooms:
                model.Add(X[op][room] == 0)

        print("\n正在计算不含主班干员的最优换班方案...\n")
        # 再次求解
        status_shift2 = solver.Solve(model)

        if status_shift2 == cp_model.OPTIMAL or status_shift2 == cp_model.FEASIBLE:
            shift2_ops = process_and_print_solution(solver, "换班次优解")
        else:
            print("求解失败：剩余干员无法满足基建最低运作要求。")

    else:
        print("求解失败：没有找到可行解（请检查约束是否冲突）。")
