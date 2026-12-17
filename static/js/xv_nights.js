/* 玄帷 · 夜班宇宙 NIGHT SHIFT UNIVERSE — 数据驱动多剧本互动叙事引擎
   收录 8 个原创值班/守夜剧本，每个含分支剧情、理智/道具/时间系统、多结局。
   进度本地存档，结局图鉴收集，通关成绩走云端排行榜。作者署名：玄编 */
(function () {
  'use strict';

  // ============ 剧本库 ============
  var STORIES = {
    lighthouse: {
      name: '深渊灯塔', en: 'THE ABYSSAL LIGHT', icon: '🗼', tag: '守塔 · 海雾 · 不归人',
      intro: '北海，雾季第三十七天。灯塔守夜人交接后只剩你一人。海图上这片水域本该空无一物——可今晚，雾里有人敲塔门。',
      items: { log: { n: '航海日志', d: '前任守塔人留下的日志，最后一页被撕掉。' }, lamp: { n: '灯油', d: '一罐备用灯油，能让灯塔再亮六小时。' }, shell: { n: '海螺', d: '一枚会发出人声的海螺，贴耳能听见求救。' }, key: { n: '铜钥匙', d: '开启地下储藏室的旧钥匙。' } },
      start: 'door',
      nodes: {
        door: { ch: '第一夜 · 塔门', title: '23:10 · 灯塔底层', text: ['海雾像湿棉被裹住整座塔。灯塔的旋转光束每十二秒扫过海面一次。', '敲门声又响了三下——不急不缓，像一个很有耐心的人。', '你看了眼航海日志：往常这个季节，从不会有船经过。'], choices: [{ t: '透过猫眼看看是谁', to: 'peek', san: -5 }, { t: '抄起灯油，先确认灯还亮着', to: 'lampcheck', add: ['lamp'] }, { t: '不理会，回顶层守着灯', to: 'toplamp', san: -3 }] },
        peek: { ch: '第一夜 · 塔门', title: '23:15 · 猫眼之外', text: ['猫眼外没有人。只有一件湿透的黄色雨衣，挂在门把手上，还在滴水。', '水，是温的。', '雨衣口袋里有枚海螺，正发出极轻的、像人说话的声音。'], choices: [{ t: '拿起海螺贴耳听', to: 'shell', san: -10, add: ['shell'] }, { t: '把雨衣和海螺丢进海里', to: 'toss', san: 3 }, { t: '退回，取来日志翻看', to: 'logread', add: ['log'] }] },
        lampcheck: { ch: '第一夜 · 灯室', title: '23:20 · 灯室', text: ['灯还好好的，光束规律地扫过黑海。', '灯油罐旁压着一张纸条，是前任守塔人的字迹：「别让它灭。它灭了，他们就知道我们在这儿。」', '楼梯下方的地下储藏室门虚掩着，钥匙就插在锁孔里。'], choices: [{ t: '拔下钥匙，打开储藏室', to: 'cellar', add: ['key'], san: -4 }, { t: '把纸条收好，加固灯室', to: 'toplamp', san: 2 }, { t: '下楼再看一眼那件雨衣', to: 'peek', san: -3 }] },
        toplamp: { ch: '第二夜 · 灯室', title: '02:40 · 灯室', text: ['三个小时过去，雾更浓了。灯塔的光束像是照进了一堵墙。', '你听见楼梯传来湿脚印的声音——一步，一步，正在往上走。', '光束扫过海面的间隙，你瞥见塔下的礁石上，站着整整一排穿黄雨衣的人，仰头看着灯。'], choices: [{ t: '把灯油全部浇下去，让灯爆亮', to: 'flare', need: 'lamp', san: -6 }, { t: '关掉灯，躲进阴影', to: 'dark', san: -12 }, { t: '对着海面吹响海螺', to: 'answer', need: 'shell', san: -8 }] },
        shell: { ch: '第二夜 · 海螺', title: '23:30 · 海螺的低语', text: ['海螺里是一个女人的声音， reversing 般倒着说：「……回来……灯塔……别……灭……回来……」', '忽然声音正过来了，清晰得像贴着耳朵：「开门，让我进去。外面太冷了。」', '你抬头，门缝里正渗进温热的水。'], choices: [{ t: '开门', to: 'let_in', san: -15 }, { t: '用海螺对着门缝，反问它是谁', to: 'question', san: -5 }, { t: '砸碎海螺', to: 'smash', san: 4 }] },
        toss: { ch: '第二夜 · 礁石', title: '23:40 · 抛入海中', text: ['雨衣落进雾里，没有溅起水花——仿佛被什么东西接住了。', '海面传来一声叹息，很轻。', '转过身，你发现塔门的锁，从里面被反锁了。钥匙不在你身上。'], choices: [{ t: '砸窗取出消防斧', to: 'escape', san: -8 }, { t: '坐等天亮', to: 'dawnwait', san: -5 }, { t: '翻日志找备用钥匙的记载', to: 'logread', need: 'log', san: -2 }] },
        logread: { ch: '第二夜 · 日志', title: '00:05 · 被撕掉的页', text: ['日志夹着一张对折的剪报：三十年前，这座灯塔的守塔人一家三口在雾夜失踪，只留下妻子的一件黄雨衣。', '报告写着：「灯从未熄灭。值守记录显示那晚有人一直在塔内。」', '可那一家的名字——和你签下的值守表上的紧急联系人，一模一样。'], choices: [{ t: '合上日志，去储藏室找答案', to: 'cellar', need: 'key', san: -6 }, { t: '把日志扔进炉子烧掉', to: 'burn', san: 2 }, { t: '对着海面念出那家人的名字', to: 'answer', san: -4 }] },
        cellar: { ch: '第三夜 · 储藏室', title: '03:33 · 地下', text: ['储藏室里堆满旧灯油桶。墙上刻着密密麻麻的正字，数不清多少。', '正字中间刻着一句话：「每灭一次灯，就多一个我们。」', '角落里有三张床铺，每张床上都放着一件叠好的黄雨衣——其中一件，还是温的。'], choices: [{ t: '把所有雨衣堆到一起点燃', to: 'pyre', san: -6 }, { t: '取走日志，回到灯室死守', to: 'toplamp', san: -3 }, { t: '躺上那张温热的床', to: 'bed', san: -15 }] },
        flare: { ch: '终局', title: '结局 · 不灭之灯', text: ['你点燃全部灯油，灯塔爆发出刺目的白光，把海雾烧穿出一个洞。', '礁石上的黄雨衣们同时抬手，像被灼退。海面传来渐远的哭声。', '天亮时，救援船到来。灯塔完好，灯还亮着。只是从此，再没人愿意接这份守夜的班。'], ending: 'light', rank: 'A' },
        dark: { ch: '终局', title: '结局 · 加入他们', text: ['灯灭的那一刻，湿脚印停在你身后。', '一只冰凉的手搭上你的肩膀，很轻，像在给你披一件雨衣。', '第二天，灯塔照常亮着。值守表上多了你的名字——字迹是你的，可你并不记得签过。'], ending: 'join', rank: 'D' },
        answer: { ch: '终局', title: '结局 · 对话深渊', text: ['你念出名字、吹响海螺，海面传来整齐的回答：「我们在等你。」', '雾散开一线，露出三十年前那艘船——它从未沉没，只是停在了时间的缝里。', '你成了新的守塔人，守着一盏灯，和一段永远不会靠岸的往事。'], ending: 'dialogue', rank: 'B' },
        let_in: { ch: '终局', title: '结局 · 门的另一侧', text: ['门开了。黄雨衣走进来，滴着温水，摘下兜帽——里面是空的。', '「谢谢你，」它用你母亲的声音说，「我冷了很久了。」', '灯塔的光第一次转向陆地，而不是海。'], ending: 'door', rank: 'C' },
        question: { ch: '终局', title: '结局 · 识破', text: ['你用倒放的声音反问，海螺里骤然寂静，随即爆出一阵非人的尖啸。', '你想起日志的警告：它们只能模仿，不能回答。', '你砸碎海螺，抱着日志守到天明。灯塔，没有灭。'], ending: 'seen', rank: 'A' },
        smash: { ch: '终局', title: '结局 · 破碎的回声', text: ['海螺碎裂，里面涌出的不是水，是一大把灰白色的、像盐一样的粉末。', '敲门声停了。雾在黎明前散去。', '你活了下来，却再也听不见海——每当靠近水边，耳边只剩倒放的寂静。'], ending: 'silence', rank: 'B' },
        escape: { ch: '终局', title: '结局 · 破窗', text: ['你砸窗翻出塔外，沿着礁石攀向 mainland。身后灯塔的光熄灭了。', '你活了下来，但报告里写：那晚灯塔无人值守，灯却亮了一整夜。', '你没敢告诉任何人，塔门是从里面锁上的。'], ending: 'escape', rank: 'B' },
        dawnwait: { ch: '终局', title: '结局 · 静候天光', text: ['你靠着门坐到天亮，一整夜没有再听见敲门。', '清晨，门缝下淌出一条温水的痕迹，蜿蜒向海。', '你开了门，塔内空无一人——只有地上多了一件叠得整齐的黄雨衣，尺码正好是你的。'], ending: 'wait', rank: 'C' },
        burn: { ch: '终局', title: '结局 · 焚档', text: ['日志在炉中蜷曲成灰。你以为烧掉了联系。', '可当夜，灯塔的光束第一次照出一个字——用雾写在海面上：「记录，是唯一的收容。你烧不掉。」', '你终于明白：烧掉档案的人，会成为档案的一部分。'], ending: 'archive', rank: 'C' },
        pyre: { ch: '终局', title: '结局 · 火葬', text: ['雨衣堆在储藏室中央燃起，火光映出墙上那些正字——它们开始一个个消失。', '天亮后，储藏室干干净净，一件雨衣也没有了。', '你辞职离开了灯塔。多年后，你仍会在雾天听见海螺的声音，呼唤你回去。'], ending: 'pyre', rank: 'A' },
        bed: { ch: '终局', title: '结局 · 第三张床', text: ['你躺上那张温热的床，被褥还带着人的体温。', '你听见灯塔依然在转，一下，一下。你很安心，因为它再也不需要你守了。', '值守表上，交接人一栏从此写着你的名字，日期是——三十年前。'], ending: 'bed', rank: 'D' }
      }
    },
    hospital: {
      name: '午夜急诊', en: 'MIDNIGHT ER', icon: '🏥', tag: '医院 · 13号病房 · 值班',
      intro: '市中心医院，凌晨值班。急诊科的灯永远不灭。今晚的排班表上，13号病房被红笔划掉了——可监控里，那间病房的灯一直亮着。',
      items: { chart: { n: '病历夹', d: '13号病房的病历，姓名一栏是空白。' }, scalpel: { n: '手术刀', d: '消毒过的手术刀，冷得刺骨。' }, pager: { n: '传呼机', d: '一部老式传呼机，反复收到同一条消息。' }, badge: { n: '工牌', d: '你的值班工牌，照片上的人有点陌生。' } },
      start: 'triage',
      nodes: {
        triage: { ch: '第一班 · 分诊台', title: '00:07 · 急诊分诊台', text: ['凌晨的急诊送来一个病人，浑身湿透，说不清自己从哪里来。', '分诊系统的病历号自动跳出：13。可你们医院根本没有13号病房。', '护士小声说：「夜班的老规矩，别提13。」'], choices: [{ t: '查看那个自动生成的病历', to: 'chart', add: ['chart'] }, { t: '先给病人安排普通床位', to: 'bedside', san: -2 }, { t: '调监控看13号病房', to: 'cctv', san: -4 }] },
        chart: { ch: '第一班 · 病历', title: '00:20 · 空白病历', text: ['病历上写着：患者主诉「记不起自己是谁」，入院时间——三十年前的今晚。', '签名栏是空的，但纸上有压痕，像刚被人拿笔写过又擦掉。', '你的传呼机响了：「13床需要复诊。」可这个号码只发给你一个人。'], choices: [{ t: '按传呼机提示去13床', to: 'room13', san: -8, add: ['pager'] }, { t: '把病历锁进柜子', to: 'bedside', san: 2 }, { t: '对着压痕哈气，显影被擦掉的字', to: 'reveal', san: -5 }] },
        bedside: { ch: '第二班 · 病床', title: '01:30 · 观察床', text: ['湿衣病人躺在观察床上，一直盯着天花板。', '他忽然开口，声音像从水底传来：「医生，你昨晚是不是也值班？」', '你明明是第一次见他。'], choices: [{ t: '回答「是」', to: 'mirror', san: -10 }, { t: '反问他昨晚是谁值班', to: 'question', san: -3 }, { t: '测量生命体征转移注意', to: 'vitals', san: 1 }] },
        cctv: { ch: '第二班 · 监控室', title: '01:45 · 监控', text: ['12号病房之后直接跳到14号。中间那块屏幕是雪花。', '你调出回放，雪花里渐渐显出一间病房——病床上躺着一个人，正是你自己。', '回放的时间戳，是明晚。'], choices: [{ t: '关掉监控，当作没看见', to: 'vitals', san: -4 }, { t: '把这段录像拷贝存档', to: 'archive', san: -6 }, { t: '去12号和14号之间的那条走廊走走', to: 'corridor', san: -12 }] },
        room13: { ch: '第三班 · 13床', title: '03:33 · 不存在的病房', text: ['走廊尽头真的有一扇门，门牌写着 13。', '病房里空无一人，只有一张病床，床单凹陷下去，像刚有人躺过。', '床头柜上放着你的工牌，和一份已经填好的死亡证明——上面的名字是你。'], choices: [{ t: '撕掉死亡证明', to: 'tear', san: 4 }, { t: '躺上那张凹陷的床', to: 'lie', san: -15 }, { t: '拿起手术刀，在门牌上刻字', to: 'carve', san: -5, need: 'scalpel' }] },
        reveal: { ch: '第三班 · 显影', title: '02:10 · 被擦掉的名字', text: ['热气一熏，压痕显出字来：「值班者即患者。今晚轮到我了。」', '字迹是你的。', '传呼机又响：「速来13床，患者就是你。」'], choices: [{ t: '去13床面对它', to: 'room13', san: -8 }, { t: '摘下工牌扔进垃圾桶', to: 'quit', san: 3 }, { t: '呼叫保安', to: 'security', san: -2 }] },
        question: { ch: '第三班 · 追问', title: '02:00 · 病人的回答', text: ['病人缓缓转过头：「昨晚？昨晚是你在这儿值班啊。你忘了？」', '他抬起手，手腕上戴着和你一模一样的工牌。', '「我们换过班了，」他说，「你没发现吗？」'], choices: [{ t: '低头看自己的工牌', to: 'badge', san: -10 }, { t: '夺过他的工牌对质', to: 'confront', san: -6 }, { t: '按呼叫铃叫人', to: 'security', san: -2 }] },
        vitals: { ch: '第三班 · 生命体征', title: '02:20 · 监护仪', text: ['监护仪上，病人的心率是 0，但人还睁着眼，看着你笑。', '你伸手去调仪器，屏幕突然显示你的名字、你的心率——也是 0。', '走廊传来推车声，越来越近。'], choices: [{ t: '冲出病房', to: 'corridor', san: -8 }, { t: '对病人做心肺复苏', to: 'cpr', san: -4 }, { t: '拔掉监护仪电源', to: 'quit', san: 2 }] },
        mirror: { ch: '终局', title: '结局 · 换班', text: ['你说「是」。病人笑了：「那就对了。」', '天亮交班时，你发现自己成了病历上那个湿透的病人，而「你」穿着白大褂，正对下一个人说：昨晚是不是也值班？', '急诊科的灯，永远不灭。'], ending: 'shift', rank: 'D' },
        tear: { ch: '终局', title: '结局 · 拒绝签署', text: ['你撕碎死亡证明，一片片丢进锐器盒。', '走廊尽头的13号门消失了。湿衣病人也消失了，只留下一张字条：「你选择记录，而不是被记录。」', '你保住了名字，也保住了这个夜班。'], ending: 'refuse', rank: 'A' },
        lie: { ch: '终局', title: '结局 · 成为患者', text: ['你躺下，床单立刻贴合你的身体，像等了很久。', '死亡证明上的字慢慢浮现完整——签名栏，就在你躺下的瞬间，有了你的笔迹。', '明晚，会有新的值班医生来查房。'], ending: 'patient', rank: 'D' },
        carve: { ch: '终局', title: '结局 · 刻下记号', text: ['你用手术刀在门牌上刻下「12.5」——一个人为的、不存在的编号。', '门牌扭曲了一下，13 变成了 12.5，走廊恢复了本该有的样子。', '规则被你改写了一点点。你活下来，还留下一道谁也抹不掉的划痕。'], ending: 'rewrite', rank: 'A' },
        archive: { ch: '终局', title: '结局 · 违规存档', text: ['你把录像存进系统。第二天，科主任问你哪来的13号病房录像。', '你说没有。可录像还在，每晚自动播放一次，里面永远是空的病床。', '从此你被安排在白班——但每晚十二点，你仍会准时醒来。'], ending: 'tape', rank: 'B' },
        security: { ch: '终局', title: '结局 · 叫来的人', text: ['保安来了，走廊灯一盏盏亮起。13号病房的门，不见了。', '湿衣病人也消失，只在地上留下一圈水渍。', '保安说：「这层楼从来没有13号。你今晚是不是太累了？」你点点头，没敢说自己看见了什么。'], ending: 'guard', rank: 'B' },
        badge: { ch: '终局', title: '结局 · 两个我', text: ['你低头，工牌上的照片正在慢慢变成病人的脸。', '「我们早就换过来了，」他说，「你只是刚发现。」', '你摘下工牌，他却已经戴上了你的——白大褂，听诊器，还有今晚的班。'], ending: 'swap', rank: 'C' },
        confront: { ch: '终局', title: '结局 · 对质', text: ['你夺过工牌，两个工牌并排——照片竟一模一样。', '病人沉默很久，然后说：「那你想让谁留下？」', '你没有回答。天亮时，病床空了，你守住了白大褂。'], ending: 'choice', rank: 'B' },
        cpr: { ch: '终局', title: '结局 · 按压', text: ['你按压他的胸口，一下，两下。他的心率回到了 60——和你的一样。', '他睁开眼：「谢谢你。现在扯平了。」', '你终于懂了：这不是救人，是换命。你多按一下，就少活一年。'], ending: 'cpr', rank: 'C' },
        corridor: { ch: '终局', title: '结局 · 12和14之间', text: ['你走进那条不存在的走廊，两侧门牌从12直接滑到14，中间是你自己的脚步声，多出一个人。', '尽头是一面镜子。镜里的你正在朝你走来，手里拿着听诊器。', '你们在镜面相遇，谁也没能走出去。'], ending: 'corridor', rank: 'D' },
        quit: { ch: '终局', title: '结局 · 辞职', text: ['你摘下工牌，扔进更衣室，头也不回地走出医院。', '身后，传呼机最后一次响起：「接班人已到。」', '你辞掉了这份工作。但从此，每逢凌晨三点三十三分，你都会梦见那间13号病房。'], ending: 'quit', rank: 'B' },
        clock: { ch: '终局', title: '结局 · 停在三点三十三', text: ['你把全院时钟拨回三小时，希望错过那个时刻。', '时间确实没有到三点三十三分——但所有人都被困在了这一刻，包括你。', '急诊科的灯，永远停在 03:33。'], ending: 'frozen', rank: 'C' }
      }
    },
    metro: {
      name: '末班地铁', en: 'THE LAST TRAIN', icon: '🚇', tag: '地铁 · 坐过站 · 空车厢',
      intro: '凌晨一点，末班地铁。你坐在第一节车厢，车厢里只有你和对面一个低头看报的人。广播报站的声音，念出了一个不存在的站名。',
      items: { ticket: { n: '车票', d: '一张单程票，打印的日期是明天。' }, paper: { n: '报纸', d: '对座那人的报纸，头版日期是三十年后。' }, phone: { n: '手机', d: '手机没有信号，但时间走得飞快。' }, map: { n: '线路图', d: '车厢里的线路图，有一站被手指抹掉了。' } },
      start: 'announce',
      nodes: {
        announce: { ch: '第一站 · 车厢', title: '01:02 · 第一节车厢', text: ['广播说：「下一站，回声路。」你查遍线路图，没有这一站。', '对面看报的人始终没翻页。', '车门关上，列车启动——你没听见轨道声，只听见很轻的、很多人在低声念叨。'], choices: [{ t: '看对座那人的报纸', to: 'paper', add: ['paper'] }, { t: '数车厢里到底有多少人', to: 'count', san: -4 }, { t: '按开门按钮', to: 'doorbtn', san: -3 }] },
        paper: { ch: '第二站 · 报纸', title: '01:15 · 三十年后', text: ['报纸头版日期是三十年后，标题写着：「末班地铁失联三十周年，车内无人幸存。」', '下方的照片里，车厢里坐着的人——包括你和对座那位，一张不少。', '对座的人翻了一页，露出你的讣告。'], choices: [{ t: '把报纸撕碎', to: 'tearPaper', san: 3 }, { t: '问对座的人「这是怎么回事」', to: 'ask', san: -6 }, { t: '低头看自己的车票', to: 'ticket', add: ['ticket'], san: -2 }] },
        count: { ch: '第二站 · 人数', title: '01:20 · 空车厢', text: ['你数了三遍：车厢里只有两个人。', '可车窗的反光里，密密麻麻坐着一车人，都低着头，都不动。', '其中一个抬起了头——是对座的自己。'], choices: [{ t: '盯着反光里的「自己」', to: 'reflection', san: -10 }, { t: '闭眼数到十再睁开', to: 'close', san: -2 }, { t: '走向下一节车厢', to: 'nextcar', san: -6 }] },
        doorbtn: { ch: '第二站 · 车门', title: '01:18 · 打不开的门', text: ['车门按钮按下去没有反应。', '车窗外的隧道墙壁在流动，像黑色的水。', '你瞥见站台一闪而过，站牌上写着你家的地址——可这趟车本不该经过你家。'], choices: [{ t: '砸窗', to: 'smashWindow', san: -8 }, { t: '回到座位，假装一切正常', to: 'seat', san: -3 }, { t: '看线路图找回声路', to: 'mapcheck', add: ['map'], san: -2 }] },
        ask: { ch: '第三站 · 对话', title: '01:40 · 对座的人', text: ['对座的人缓缓抬头，脸你没有印象，却觉得熟悉。', '「我们每天都坐这趟车，」他说，「三十年了。你忘了？每天你都坐在我对面。」', '「今天是第几天了？」他问。'], choices: [{ t: '回答「第一天」', to: 'firstday', san: -8 }, { t: '问「你是谁」', to: 'who', san: -5 }, { t: '不回答，走向车头', to: 'headcar', san: -4 }] },
        ticket: { ch: '第三站 · 车票', title: '01:45 · 明天', text: ['车票上的日期是明天。可今天的车，怎么会卖明天的票？', '检票员的剪口，是今天的时间。', '你忽然意识到：这趟车不在今天开——它在你「本该死掉的那天」开。'], choices: [{ t: '把车票投进垃圾桶', to: 'tossTicket', san: 3 }, { t: '拿车票去问检票员', to: 'conductor', san: -6 }, { t: '坐回座位等下一站', to: 'seat', san: -3 }] },
        reflection: { ch: '终局', title: '结局 · 反光中的自己', text: ['反光里的「你」缓缓转过头，眼神空洞：「你终于看见我了。」', '你伸手触碰车窗，玻璃那侧的手也伸过来——两只手在玻璃上重合。', '你成了车窗反光里的乘客，坐着看下一个你，低头看报。'], ending: 'glass', rank: 'D' },
        tearPaper: { ch: '终局', title: '结局 · 撕碎预言', text: ['你把报纸撕成碎片，扔出车窗外。碎片飞散，像一群白色的鸟。', '广播宣布：「下一站，终点。」车门开了，外面是清晨的站台。', '你下了车。报纸上的未来，被你亲手撕掉。'], ending: 'tear', rank: 'A' },
        firstday: { ch: '终局', title: '结局 · 第几天', text: ['你说「第一天」。对座的人摇头：「不，是第三十七天。你总说第一天。」', '列车到站，你随着人流下车，明天又会坐上同一班车。', '你开始计算：到底过了多少天，才让你忘记自己已经坐了三十七年。'], ending: 'loop', rank: 'C' },
        who: { ch: '终局', title: '结局 · 对座的人', text: ['他报出你的名字——然后说出你的生日、你家的地址、你最深的秘密。', '「我是每天提醒你下车的你，」他说，「可你从来不听。」', '车到站了。他起身下车，你留在座位上，第一次感到害怕。'], ending: 'other', rank: 'B' },
        headcar: { ch: '终局', title: '结局 · 车头', title2: '', text: ['你走到车头，驾驶室空无一人，列车却跑得飞快。', '控制台上贴着一张纸：「本车终点：回声路。乘客：1人。司机：已于三十年前下车。」', '你握住方向盘，第一次，列车有了新的司机。'], ending: 'driver', rank: 'B' },
        smashWindow: { ch: '终局', title: '结局 · 破窗', text: ['你砸碎车窗，伸手去抓隧道壁——抓到的却是冰冷的水。', '你被拽出车厢，眼前一黑。', '第二天新闻：「末班地铁乘客坠轨，身份不明。」车厢里，对座的人翻过一页报纸，继续看。'], ending: 'fall', rank: 'D' },
        close: { ch: '终局', title: '结局 · 闭眼', text: ['你闭眼数到十。再睁开，车厢空了，对座的人不见了，广播恢复正常的站名。', '车票还在手里，日期变回了今天。', '你活了下来。只是从此，你再也不敢坐末班车。'], ending: 'blink', rank: 'A' },
        nextcar: { ch: '终局', title: '结局 · 下一节车厢', text: ['你穿过连接门，第二节车厢空无一人。第三节也是。', '直到最后一节——里面堆满座椅，每张座椅上都坐着一个你，低着头。', '最靠近你的那个抬起头：「你来接替我了？」'], ending: 'many', rank: 'D' },
        seat: { ch: '终局', title: '结局 · 坐回来', text: ['你回到座位，闭上眼告诉自己：这只是太累了。', '广播念到「回声路」时，你睁开眼——车厢里只剩你一人，报纸落在对面座位上。', '列车继续开，驶向一个不报站名的方向。'], ending: 'stay', rank: 'C' },
        mapcheck: { ch: '终局', title: '结局 · 抹掉的站', text: ['线路图上，回声路的位置有一道新鲜的指痕，把站名抹掉了。', '你用指甲刮开那层印痕，底下的字浮现：「回声路——本站仅在乘客记住时存在。」', '你记下了它。于是它存在了。列车，停在了一个不该存在的站台。'], ending: 'remember', rank: 'A' },
        tossTicket: { ch: '终局', title: '结局 · 丢票', text: ['你把车票丢进垃圾桶。广播立刻改口：「本车终点站已取消，请乘客下车。」', '车门开了，外面是黎明的站台，正常得不能再正常。', '你下了车。垃圾桶里的车票，自己烧成了灰。'], ending: 'drop', rank: 'A' },
        conductor: { ch: '终局', title: '结局 · 检票员', title2: '', text: ['检票员从车厢尽头走来，制服整齐，脸却是空白的。', '他看了眼你的票：「这趟车，你不该上。」', '「那我该上哪趟？」你问。他指向窗外——另一列地铁，正与你并行，车窗里坐着活着的你。'], ending: 'wrongtrain', rank: 'B' },
        seat2: { ch: '终局', title: '结局 · 座位', text: ['你坐回原位，对座的人把报纸翻到最后一版，露出今天的日期。', '「你终于回来了，」他说，「刚才那趟车，你没赶上。」', '你好像明白了：你一直在这趟车上，从未下过。'], ending: 'seat', rank: 'C' }
      }
    },
    station: {
      name: '雪线哨所', en: 'THE SNOWLINE POST', icon: '🏔️', tag: '雪山 · 雷达 · 求救信号',
      intro: '海拔四千米的雷达哨所，冬天封山，通讯中断。你是唯一的值守员。今夜雷达上出现一个缓慢移动的光点——它在向你靠近， yet 雪地上没有脚印。',
      items: { radio: { n: '电台', d: '短波电台，只能收不能发。' }, flare: { n: '信号弹', d: '一发信号弹，能照亮雪坡。' }, log: { n: '值守日志', d: '前任留下的日志，写着「别回应第二次呼叫」。' }, rifle: { n: '猎枪', d: '防熊的猎枪，只有两发子弹。' } },
      start: 'radar',
      nodes: {
        radar: { ch: '第一夜 · 雷达', title: '22:30 · 雷达室', text: ['雷达屏上，一个光点从北方缓缓移动，速度像人走路。', '可这里是封山的雪线，没有人能在齐腰深的雪里行走。', '短波电台突然滋滋作响，传来一个微弱的声音：「……哨所，听到请回答。」'], choices: [{ t: '回应电台呼叫', to: 'answer', san: -6 }, { t: '拿起日志查「第二次呼叫」', to: 'logread', add: ['log'] }, { t: '发射信号弹照亮光点', to: 'flare', need: 'flare', san: -4 }] },
        answer: { ch: '第二夜 · 电台', title: '00:15 · 回应', text: ['你按下通话键：「哨所收到，请报身份。」', '对方沉默几秒，然后说：「我是三年前的你。我被困在雪坡上，救我。」', '声音和你一模一样。'], choices: [{ t: '继续对话，问细节', to: 'detail', san: -8 }, { t: '切断电台电源', to: 'cut', san: 3 }, { t: '拿猎枪警戒窗外', to: 'window', need: 'rifle', san: -4 }] },
        logread: { ch: '第二夜 · 日志', title: '00:30 · 值守日志', text: ['日志写着：「若电台呼叫，只可回应一次。回应第二次的人，会 replaces 你站在这里。」', '最后一页：「三年前，我就是回应了第二次的那个。现在轮到下一个了。」', '字迹，是你的。'], choices: [{ t: '把日志烧掉', to: 'burn', san: 2 }, { t: '去电台前守着，绝不回应第二次', to: 'guardRadio', san: -3 }, { t: '拿信号弹 illumination 雪坡', to: 'flare', need: 'flare', san: -4 }] },
        flare: { ch: '第三夜 · 雪坡', title: '03:33 · 光', text: ['信号弹划破夜空，雪坡被照得雪亮。', '光点停下了。雪地上，站着一个人——穿着和你一样的哨所制服，仰头看着你。', '他的脸，是你的脸。他抬起手，做出「放下信号弹」的口型。'], choices: [{ t: '放下信号弹', to: 'obey', san: -10 }, { t: '举枪瞄准', to: 'aim', need: 'rifle', san: -8 }, { t: '跑回雷达室锁门', to: 'lock', san: -5 }] },
        detail: { ch: '第三夜 · 追问', title: '01:00 · 三年前的你', text: ['「你被困在哪？」你问。', '「就在窗外，」那个声音说，「我敲了三年门，你一次都没开。」', '窗外，真的传来三下敲击——不急不缓。'], choices: [{ t: '开门', to: 'open', san: -15 }, { t: '对着电台说「我不是他」', to: 'deny', san: -4 }, { t: '查看雷达上光点的距离', to: 'distance', san: -3 }] },
        cut: { ch: '终局', title: '结局 · 切断', text: ['你拔掉电台电源，声音戛然而止。', '窗外没有再传来敲击。天亮后，救援队上山，发现雪坡上有一具冻僵的尸体——穿着哨所制服，脸被雪盖住。', '他们问你怎么看。你说：「我没回应第二次。」'], ending: 'cut', rank: 'A' },
        burn: { ch: '终局', title: '结局 · 焚日志', text: ['你烧掉日志，以为斩断了循环。', '可那天夜里，电台自己响了：「你烧掉的是提醒，不是诅咒。第二次呼叫，还是会来。」', '你终于明白：日志不是警告，是循环的一部分。烧掉它，只是让下一个值守员也忘了。'], ending: 'burn', rank: 'C' },
        guardRadio: { ch: '终局', title: '结局 · 守住', text: ['你守在电台前，一整夜没有回应第二次呼叫。', '光点在雪坡上停到天亮，然后消失。', '三年来，第一次有人撑过了这一夜。日志的最后一页，字迹慢慢变淡——循环，被你打破了。'], ending: 'guard', rank: 'A' },
        obey: { ch: '终局', title: '结局 · 服从', text: ['你放下信号弹。窗外的人点点头，缓缓走进黑暗。', '第二天，你在哨所醒来，一切如常——只是日志上多了一行你写的字：「别回应第二次呼叫。」', '你已经不记得昨晚发生了什么。'], ending: 'obey', rank: 'C' },
        aim: { ch: '终局', title: '结局 · 两发子弹', title2: '', text: ['你举枪，第一发打中他的肩膀——他没有一个踉跄。', '第二发打中他的脸，雪地上什么也没留下。', '你扣下扳机时突然想起：猎枪里，从来只有两发子弹。而窗外的积雪上，多了第三具尸体——你的。'], ending: 'shot', rank: 'D' },
        lock: { ch: '终局', title: '结局 · 锁门', text: ['你锁死雷达室的门，蜷在角落里等天亮。', '门外的敲击声，一下，一下，和你的心跳同一个节奏。', '天亮时门开了，没有人。只有雪地上一个从外向内的掌印——印在你的门上，是温的。'], ending: 'lock', rank: 'B' },
        open: { ch: '终局', title: '结局 · 开门', text: ['你打开门。雪地里站着三年前的你，冻得发青，说：「终于开出来了。」', '他走进屋，你走出屋。门在身后关上。', '三年前的你坐到雷达前，翻开日志，写下第一行：「别回应第二次呼叫。」'], ending: 'swap', rank: 'D' },
        deny: { ch: '终局', title: '结局 · 否认', text: ['你说：「我不是他，他是三年前的你，我是现在的我。」', '电台那头沉默很久，然后笑了：「对啊。所以你为什么还在替他值班？」', '你愣住了。窗外，雪停了，光点也不见了。'], ending: 'deny', rank: 'B' },
        distance: { ch: '终局', title: '结局 · 距离', text: ['雷达显示光点距哨所正好三公里——三年前，你失踪的地点。', '信号以光速传播，可它发出的时间，被延迟了整整三年。', '你接收到的是三年前的求救。而现在的你，就是那个求救者。'], ending: 'signal', rank: 'B' },
        window: { ch: '终局', title: '结局 · 警戒', text: ['你握枪盯着窗外的黑暗，一整夜。', '什么也没来。天亮时，你在窗台发现一排脚印——从外向内，又从内向外，只有你一个人的尺码。', '你终于明白：那个「你」，一直是你自己。'], ending: 'watch', rank: 'C' }
      }
    },
    dorm: {
      name: '镜面宿舍', en: 'THE MIRROR DORM', icon: '🪞', tag: '宿舍 · 204 · 室友',
      intro: '暑假留校，宿舍楼只剩你一个人。可你的室友明明回家了，床铺却每晚都整整齐齐。今晚，204室的门自己开了，里面亮着灯。',
      items: { photo: { n: '合影', d: '你和室友的合影，他的一半脸被划掉了。' }, key: { n: '备用钥匙', d: '204的备用钥匙，一直在你抽屉里。' }, mirror: { n: '小镜子', d: '室友留下的化妆镜，镜面蒙着一层雾。' }, note: { n: '便签', d: '门缝下的便签：「今晚别锁门。」' } },
      start: 'hallway',
      nodes: {
        hallway: { ch: '第一夜 · 走廊', title: '22:50 · 宿舍走廊', text: ['整栋楼安静得能听见日光灯的电流声。', '204室的门虚掩着，透出暖黄的灯光——那间房，暑假该是锁着的。', '门缝下塞着一张便签：「今晚别锁门。」字迹像你的。'], choices: [{ t: '推门进去', to: 'enter', san: -6, add: ['note'] }, { t: '回寝室拿备用钥匙', to: 'getkey', add: ['key'] }, { t: '贴着门听里面的动静', to: 'listen', san: -4 }] },
        enter: { ch: '第二夜 · 204室', title: '23:30 · 204室', text: ['204和你的宿舍一模一样，连床单的褶皱都相同。', '书桌上放着一张合影——你和室友，可他的半张脸被划掉了。', '床上坐着一个人，背对着你，穿着室友的衣服。'], choices: [{ t: '叫他名字', to: 'call', san: -8 }, { t: '拿起合影细看', to: 'photo', add: ['photo'], san: -3 }, { t: '悄悄退出去', to: 'retreat', san: 2 }] },
        getkey: { ch: '第二夜 · 钥匙', title: '23:20 · 抽屉', text: ['备用钥匙一直在抽屉里，可钥匙齿上沾着新鲜的、温热的水。', '你的抽屉，什么时候被打开过？', '钥匙串上还挂着一面小镜子，镜面蒙着雾，像有人刚对着它呼吸过。'], choices: [{ t: '用镜子照自己', to: 'mirror', add: ['mirror'], san: -6 }, { t: '拿钥匙去开204', to: 'unlock', san: -4 }, { t: '把钥匙锁回抽屉', to: 'retreat', san: 2 }] },
        listen: { ch: '第二夜 · 门后', title: '23:10 · 倾听', text: ['门后有人在说话，是你的声音：「……今晚别锁门……」', '一字一句，正是便签上的内容——可你从没说过这句话。', '门内的脚步声停了。它知道你在听。'], choices: [{ t: '推门进去对质', to: 'enter', san: -6 }, { t: '跑回自己宿舍锁门', to: 'lockself', san: -3 }, { t: '用手机录音', to: 'record', san: -2 }] },
        call: { ch: '第三夜 · 对质', title: '03:33 · 床边', text: ['你喊出室友的名字。那人缓缓转过头——是你的脸。', '「我才是住204的那个，」他说，「你只是每晚来串门的客人。」', '桌上两面镜子，映出两个你，分不出真假。'], choices: [{ t: '照镜子确认自己', to: 'mirrorTest', need: 'mirror', san: -10 }, { t: '夺过合影，看被划掉的是谁', to: 'photoReveal', need: 'photo', san: -6 }, { t: '夺门而出', to: 'flee', san: -5 }] },
        photo: { ch: '第三夜 · 合影', title: '00:40 · 被划掉的脸', text: ['合影上被划掉的，不是室友——是你自己。', '照片背面写着：「留校名单：1人。室友已于上学期退学。」', '可明明，整个学期你都和他住在一起。'], choices: [{ t: '把合影撕了', to: 'tearPhoto', san: 3 }, { t: '去找床上那个人问清楚', to: 'call', san: -6 }, { t: '对照小镜子', to: 'mirrorTest', need: 'mirror', san: -6 }] },
        unlock: { ch: '第三夜 · 开门', title: '00:30 · 锁', text: ['钥匙插进锁孔，门自己开了。', '204里空无一人，只有一面落地镜，镜中的房间比现实多了一扇门。', '镜中的你，正从那扇门里走出来。'], choices: [{ t: '走进镜中的门', to: 'through', san: -15 }, { t: '用镜子砸碎落地镜', to: 'smashMirror', need: 'mirror', san: 4 }, { t: '关门离开', to: 'retreat', san: 2 }] },
        mirrorTest: { ch: '终局', title: '结局 · 镜中', text: ['你举起镜子——镜里的你，动作慢了半拍。', '「你才是客人，」镜里的你说，「每晚12点，你会来204看看，然后忘掉。」', '你放下镜子，转身离开。身后的204，灯灭了。'], ending: 'mirror', rank: 'B' },
        photoReveal: { ch: '终局', title: '结局 · 被划掉的我', text: ['你夺过合影，对着光——被划掉的是你，划痕下压着一行小字：「他留校，我回家。」', '原来暑假留校的从来不是你。你是那个「每晚来串门」的记忆。', '天亮时，204空了。你也从留校名单上消失了。'], ending: 'erased', rank: 'D' },
        tearPhoto: { ch: '终局', title: '结局 · 撕碎合影', text: ['你撕碎合影，碎片落地的瞬间，床上的人消失了。', '204恢复了空房间的样子，暑期的寂静重新回来。', '你回到自己的宿舍，门好好锁着。只是从此，你再也不照镜子。'], ending: 'tear', rank: 'A' },
        flee: { ch: '终局', title: '结局 · 逃', text: ['你冲出204，跑到楼下。回头看，四楼的204灯还亮着。', '第二天，你发现自己的学生证上，宿舍号写的是——204。', '你逃了一夜，却逃不出那个房间。'], ending: 'flee', rank: 'C' },
        through: { ch: '终局', title: '结局 · 镜之门', text: ['你走进镜中的门，身后传来关门声。', '现实里的204，床上多了一个人，背对着门坐着，穿着你的衣服。', '每当有人推门，他就说：「我才是住204的那个。」'], ending: 'through', rank: 'D' },
        smashMirror: { ch: '终局', title: '结局 · 击碎', text: ['你砸碎落地镜，碎片里映出无数个你，每一个都在说「别锁门」。', '碎片落地，声音停止。204空了，合影上的你，脸重新清晰起来。', '你活了下来，但从此镜子里，你总要慢半拍才出现。'], ending: 'smash', rank: 'A' },
        retreat: { ch: '终局', title: '结局 · 退出', text: ['你退回自己的宿舍，锁上门，把钥匙从门缝塞出去。', '一夜平安。天亮时，204的门开着，里面干干净净。', '你选了不回应。有些房间，进去就需要代价。'], ending: 'retreat', rank: 'B' },
        getkey2: { ch: '终局', title: '结局 · 钥匙', text: ['你攥着温热的钥匙，终于明白：那不是备用钥匙，是某人还给你的。', '还钥匙的人，此刻正站在204的窗边，穿着你的衣服，朝你挥手。'], ending: 'key', rank: 'C' },
        lockself: { ch: '终局', title: '结局 · 反锁', text: ['你跑回宿舍反锁门，用椅子顶住。', '门外传来钥匙转动的声音——是从里面锁的锁，正在从外面被打开。', '你终于想起：便签上写的是「今晚别锁门」。你违反了这个规矩。'], ending: 'locked', rank: 'D' },
        record: { ch: '终局', title: '结局 · 录音', text: ['你录下门后的声音。播放时，里面是你的声音，说：「这是第几次了？」', '录音的时长是三年。你按下的只是三秒。', '有些夜晚，会被无限期地录下去。'], ending: 'record', rank: 'C' }
      }
    },
    orphanage: {
      name: '回声福利院', en: 'THE ECHO ORPHANAGE', icon: '🧸', tag: '福利院 · 童谣 · 藏起来的孩子',
      intro: '你临时顶替夜班，看护山间的回声福利院。孩子们都睡了，可三楼的儿歌房，传来整齐的、奶声奶气的 counting——「一、二、三……」，数到十三，又从头开始。',
      items: { doll: { n: '布娃娃', d: '一个缺了眼睛的布娃娃，抱着它会有温度。' }, bell: { n: '铃铛', d: '院长的铜铃，摇响能让孩子们安静。' }, list: { n: '点名册', d: '今晚的点名册，有13个名字，可床上只有12个孩子。' }, chalk: { n: '粉笔', d: '一支粉笔，能在墙上画出看不见的门。' } },
      start: 'lobby',
      nodes: {
        lobby: { ch: '第一夜 · 大厅', title: '22:00 · 福利院大厅', text: ['院长临走前说：「三楼的儿歌房，别进去。孩子们数到十三就该睡了。」', '可现在，三楼的儿歌还在数：「……十一、十二、十三……」然后又从头，一遍一遍。', '点名册摊在大厅桌上，13个名字，最后一行是空的。'], choices: [{ t: '拿起点名册核对', to: 'roll', add: ['list'] }, { t: '摇铜铃让孩子们安静', to: 'bell', need: 'bell', san: 3 }, { t: '上三楼儿歌房看看', to: 'nursery', san: -6 }] },
        roll: { ch: '第二夜 · 点名册', title: '23:00 · 第十三个名字', text: ['点名册第13个名字被人用铅笔轻轻涂掉了，依稀能辨出——是你的名字。', ' beds 只有12张，可院长说，今晚有13个孩子。', '楼上传来儿歌：「…… thirteenth 来了，欢迎回家……」'], choices: [{ t: '把自己名字擦得更干净', to: 'erase', san: 3 }, { t: '上三楼找那个「第十三个」', to: 'nursery', san: -8 }, { t: '摇铃集合所有孩子', to: 'bell', need: 'bell', san: 2 }] },
        nursery: { ch: '第三夜 · 儿歌房', title: '03:33 · 三楼', text: ['儿歌房里，十二个孩子围成一圈，中间空着一个位置。', '他们齐声数：「……十二、十三——」数到十三，一起看向那个空位。', '空位的地上，放着一个缺眼睛的布娃娃，正对着你。'], choices: [{ t: '走进圈里，坐上那个空位', to: 'sit', san: -15 }, { t: '拿起布娃娃', to: 'doll', add: ['doll'], san: -6 }, { t: '用粉笔在墙上画一扇门', to: 'doorDraw', need: 'chalk', san: -4 }] },
        bell: { ch: '第三夜 · 铃', title: '00:30 · 铜铃', text: ['你摇响铜铃，儿歌戛然而止。', '十二个孩子齐刷刷站起来，说：「老师，我们数完了，第十三个来了。」', '他们同时指向你身后。'], choices: [{ t: '回头看', to: 'behind', san: -10 }, { t: '再摇一次铃', to: 'bellAgain', need: 'bell', san: -5 }, { t: '数一数孩子的人数', to: 'countKids', san: -4 }] },
        sit: { ch: '终局', title: '结局 · 第十三个', text: ['你坐进空位，孩子们笑了，重新开始数：「一、二、三……」', '你成了第十三个孩子。天亮时，点名册上你的名字，变得清晰工整。', '下一班夜班老师，会数到十三，然后看你一眼。'], ending: 'thirteen', rank: 'D' },
        doll: { ch: '终局', title: '结局 · 布娃娃', text: ['你抱起布娃娃，它缺眼睛的位置，缓缓长出一只眼——看着你。', '「谢谢你抱我，」娃娃用孩子的声音说，「我已经等了很久，想有人陪我数完。」', '你把它放回空位，轻轻带上门。儿歌，终于停了。'], ending: 'doll', rank: 'A' },
        doorDraw: { ch: '终局', title: '结局 · 墙上的门', text: ['你用粉笔画了一扇门，推它——门竟然开了，通向室外走廊。', '你把十二个孩子一个个领出去，最后回来，对空位说：「数完了，都回家了。」', '儿歌房的灯灭了。粉笔画的门，也慢慢消失在墙上。'], ending: 'door', rank: 'A' },
        erase: { ch: '终局', title: '结局 · 涂掉', text: ['你用力擦掉点名册上自己的名字，直到纸都磨破。', '三楼的儿歌数到十三，突然卡住了，像找不到下一个数。', '你熬到天亮。点名册上，你的名字不见了——可你记得，自己原本是想留下来的。'], ending: 'erase', rank: 'B' },
        behind: { ch: '终局', title: '结局 · 身后', text: ['你回头，什么也没有。再转回来，十二个孩子变成了十三个。', '多出来的那个，穿着你的衣服，冲你笑：「你终于来了，我数了好久。」', '你张嘴，却发出和孩子一样的、奶声奶气的数数声。'], ending: 'behind', rank: 'D' },
        bellAgain: { ch: '终局', title: '结局 · 第二声铃', text: ['你又摇一次铃。这一次，孩子们没有停，反而数得更快：「……十二、十三！」', '铜铃在你手里裂开，里面掉出一张纸条：「第十三个，就是摇铃的人。」', '你放下铃，发现自己的手，变小了。'], ending: 'bell', rank: 'C' },
        countKids: { ch: '终局', title: '结局 · 十二还是十三', text: ['你数了三遍：十二个孩子。可点名册写着十三个。', '「有一个孩子，从来不出现在人数里，」最靠边的孩子说，「他负责数数。」', '你忽然明白：儿歌里那个数数的声音，不是孩子——是「第十三个」，它一直藏在你们中间。'], ending: 'counter', rank: 'B' }
      }
    },
    archive: {
      name: '深夜档案馆', en: 'THE NIGHT ARCHIVE', icon: '🗄️', tag: '档案馆 · 错架 · 不该存在的卷宗',
      intro: '你被派去整理深夜档案馆的旧卷宗。规则只有一条：编号按序归档，绝不要打开没有编号的卷宗。可今晚，书架上多出一排没有编号的黑色卷宗，而且——它们在呼吸。',
      items: { stamp: { n: '归档章', d: '「已归档」红章，盖过即封存。' }, lamp: { n: '台灯', d: '一盏绿罩台灯，光线之外什么都看不清。' }, card: { n: '索引卡', d: '一张索引卡，指向一卷不存在的档案。' }, glove: { n: '白手套', d: '翻阅旧卷宗的手套，指尖有磨损。' } },
      start: 'desk',
      nodes: {
        desk: { ch: '第一夜 · 值班台', title: '23:00 · 档案馆值班台', text: ['值夜规则贴在墙上：「按编号归档；无编号者，原封不动，切勿开启。」', '今晚的书架上，多出一排黑色卷宗，脊背上没有编号，表面有极轻微的起伏——像呼吸。', '你的归档章就放在桌上，红得发亮。'], choices: [{ t: '拿起归档章检查', to: 'stamp', add: ['stamp'] }, { t: '戴上白手套去碰黑卷宗', to: 'touch', need: 'glove', san: -6 }, { t: '翻索引卡找这排卷宗的记录', to: 'index', add: ['card'], san: -3 }] },
        stamp: { ch: '第二夜 · 归档章', title: '00:15 · 红章', text: ['归档章的印泥是温的，像刚有人用过。', '你试盖一张纸，印出来不是「已归档」，而是——「已归档 · 你」。', '章柄上刻着一行小字：「每一次归档，都有人留下。」'], choices: [{ t: '把章盖在黑卷宗上', to: 'sealBlack', need: 'stamp', san: -4 }, { t: '把章锁进抽屉', to: 'lockStamp', san: 2 }, { t: '用章盖自己的手背', to: 'stampSelf', san: -10 }] },
        touch: { ch: '第二夜 · 黑卷宗', title: '00:30 · 呼吸', text: ['白手套刚碰到黑卷宗，它就停止了呼吸。', '卷宗自己翻开一页，上面是你的笔迹，写着今晚的日期，和一句：「你终于来了。」', '页面下方，是一份还没写完的归档记录——记录人一栏，正缓缓浮现你的名字。'], choices: [{ t: '合上卷宗，盖章封存', to: 'sealBlack', need: 'stamp', san: 3 }, { t: '继续往下读', to: 'readMore', san: -10 }, { t: '把卷宗插回原位', to: 'shelf', san: 2 }] },
        index: { ch: '第三夜 · 索引卡', title: '01:00 · 不存在的档案', text: ['索引卡上写着：「编号 AV-000：值夜者本人。位置：本架第三排。」', '你数到第三排，那里空着一个位置，大小正好躺下一个人。', '卡片背面，用铅笔写着：「归档即消失。你读过这张卡，已经来不及了。」'], choices: [{ t: '把索引卡烧掉', to: 'burnCard', san: 3 }, { t: '躺进那个空位', to: 'lieShelf', san: -15 }, { t: '用台灯照亮第三排', to: 'lightShelf', need: 'lamp', san: -4 }] },
        sealBlack: { ch: '终局', title: '结局 · 封存', text: ['你把红章重重盖在黑卷宗上。呼吸停了，卷宗变得普通而安静。', '天亮时，那排黑卷宗不见了，架上只剩编号齐全的卷宗。', '归档章的印泥，从此再没有温热过。你守住了规则。'], ending: 'seal', rank: 'A' },
        lockStamp: { ch: '终局', title: '结局 · 锁章', text: ['你把归档章锁进抽屉。整夜，黑卷宗的呼吸越来越急，像在憋气。', '天亮时，抽屉里的章不见了，桌上多了一张盖好的归档单：「归档人：你。归档时间：昨夜。」', '你没能阻止归档——只是这一次，被归档的是你自己。'], ending: 'locked', rank: 'C' },
        stampSelf: { ch: '终局', title: '结局 · 归档自己', text: ['你把章盖在自己手背上，印记渗进皮肤：「已归档 · 你」。', '你忽然看不见了——不，是档案馆看不见你了。你成了架上一卷没有编号的黑卷宗，开始呼吸。', '下一个值夜者，会戴上白手套，翻开你。'], ending: 'self', rank: 'D' },
        readMore: { ch: '终局', title: '结局 · 读到自己', text: ['你往下读，卷宗记录了你的一生——直到今晚这一刻。', '最后一行正在被写出来：「……他读到这里，抬头，发现档案馆空了。」', '你抬头，灯还亮着，架子还在，可所有卷宗的编号，都变成了你的名字。'], ending: 'read', rank: 'D' },
        shelf: { ch: '终局', title: '结局 · 归位', text: ['你把黑卷宗插回原位，不看，不问。', '它恢复了呼吸，缓慢而均匀，像终于被允许存在。', '你熬到天亮。临走前，你瞥见架子上多了一卷——编号是你的工号，脊背温热。'], ending: 'shelf', rank: 'B' },
        burnCard: { ch: '终局', title: '结局 · 焚卡', text: ['你烧掉索引卡。第三排的空位消失了，书架恢复平整。', '可灰烬里留下一行没烧尽的字：「你烧掉的是索引，不是档案。档案，已经记下你了。」', '你辞了这份夜班。档案馆，从此每晚多一卷无编号的黑卷宗。'], ending: 'burn', rank: 'B' },
        lieShelf: { ch: '终局', title: '结局 · 归档位', text: ['你躺进第三排的空位，大小分毫不差。', '局面泛起黑色的纸纹，你的呼吸慢下来，和那些黑卷宗同步了。', '天亮时，架上多了一卷没有编号的卷宗，微微起伏——它在呼吸。'], ending: 'lie', rank: 'D' },
        lightShelf: { ch: '终局', title: '结局 · 照亮', text: ['你用台灯照向第三排，光落处，空位里浮出一行字：「这里归档的，都是选择不看的人。」', '你放慢呼吸，把灯调到最亮，照着那行字读了一整夜。', '天亮时，字消失了。你终于看清了规则——却选择继续值夜，守护这个秘密。'], ending: 'light', rank: 'A' }
      }
    },
    elevator: {
      name: '午夜电梯', en: 'THE MIDNIGHT ELEVATOR', icon: '🛗', tag: '电梯 · 楼层 · 不该到达的层',
      intro: '你是写字楼的夜班保安。监控显示，一部电梯凌晨两点还在运行——它在 1 楼和 14 楼之间反复，可这栋楼只有 13 层。你决定亲自进去看看。',
      items: { key: { n: '万能钥匙', d: '保安的万能钥匙，能打开大部分楼层。' }, radio: { n: '对讲机', d: '和监控室联络的对讲机，此刻只有杂音。' }, note: { n: '巡检表', d: '巡检表上，14 楼那一栏被人反复涂改。' }, photo: { n: '合影', d: '保安室的合影，你身后那部电梯的门牌写着 14。' } },
      start: 'lobby',
      nodes: {
        lobby: { ch: '第一夜 · 大堂', title: '02:00 · 一楼大堂', text: ['监控屏上，电梯的数字停在 14，又缓缓降到 1，再升到 14——像有人在反复乘坐。', '可这栋楼，最高只有 13 层。', '对讲机滋滋响，监控室的声音断断续续：「那部电梯……别一个人……」'], choices: [{ t: '拿对讲机确认监控室的话', to: 'radio', add: ['radio'], san: -3 }, { t: '查巡检表上14楼的涂改', to: 'log', add: ['note'], san: -2 }, { t: '直接进入电梯', to: 'inside', san: -6 }] },
        radio: { ch: '第二夜 · 对讲机', title: '02:10 · 杂音', text: ['对讲机里，监控室的声音突然清晰：「我们监控里，你正走进电梯。」', '可你还站在一楼大堂，一步没动。', '你抬头，电梯门正好打开——里面空无一人，数字却从 14 开始往下跳。'], choices: [{ t: '走进去', to: 'inside', san: -8 }, { t: '对着对讲机说「我就在大堂」', to: 'argue', san: -4 }, { t: '按急停按钮', to: 'estop', san: 2 }] },
        log: { ch: '第二夜 · 巡检表', title: '02:15 · 十四楼', text: ['巡检表上，14 楼那栏被涂改了几十次，最早一次是三十年前。', '涂改的笔迹，和你现在握笔的习惯一模一样。', '最后一行写着：「14 楼住着那个没能下电梯的人。今晚轮到他换班。」'], choices: [{ t: '烧掉巡检表', to: 'burn', san: 3 }, { t: '坐电梯去14楼看看', to: 'inside', san: -8 }, { t: '用万能钥匙锁死电梯', to: 'locklift', need: 'key', san: 2 }] },
        inside: { ch: '第三夜 · 轿厢', title: '02:33 · 电梯里', text: ['电梯门合上，轿厢缓缓上升。', '楼层数字跳到 13 之后，没有停，继续往上——14。', '门开了。外面是一条和你巡检过的走廊一模一样的走廊，只是所有门牌都写着 14。', '走廊尽头站着一个人，穿着你的保安制服，背对着你。'], choices: [{ t: '叫他', to: 'call', san: -8 }, { t: '退回电梯，拼命按1楼', to: 'back', san: -4 }, { t: '走进14楼的走廊', to: 'corridor', san: -12 }] },
        argue: { ch: '终局', title: '结局 · 两个位置', text: ['你对着对讲机说：「我就在一楼大堂！」', '监控室沉默很久，然后说：「可是……监控里的你，刚刚走进了电梯，上了14楼。」', '你低头，发现自己脚下的地板，正在变成电梯的金属纹路。'], ending: 'two', rank: 'C' },
        estop: { ch: '终局', title: '结局 · 急停', text: ['你按下急停，电梯停在 13 和 14 之间，不动了。', '对讲机恢复清晰：「干得好。它上不来，我们也下不去。」', '你在黑暗里等到天亮。从那以后，那部电梯再没在夜里运行过。'], ending: 'stop', rank: 'A' },
        burn: { ch: '终局', title: '结局 · 焚表', text: ['你烧掉巡检表，那些涂改的痕迹在火里卷曲。', '当夜，电梯安静了。可第二天，巡检表自己出现在桌上，空白处多了一行你的字迹。', '你终于明白：烧掉记录的人，会变成记录的一部分。'], ending: 'burn', rank: 'C' },
        locklift: { ch: '终局', title: '结局 · 锁死', text: ['你用万能钥匙从外部锁死电梯门。', '深夜，门内传来持续的、有节奏的拍打——像有人在里面，一天 thirty 年地按着开门键。', '你没有开门。这是你做过最艰难、也最正确的决定。'], ending: 'lock', rank: 'A' },
        call: { ch: '终局', title: '结局 · 另一个我', text: ['你喊出声。那人转过身——是你的脸，只是眼神空洞。', '「我在这儿值了三十年班，」他说，「就等着有人来换我。你来了。」', '电梯门在你身后关上。第二天，监控里那部电梯， restoring 正常，只是保安室多了一张你的合影。'], ending: 'swap', rank: 'D' },
        back: { ch: '终局', title: '结局 · 退回', text: ['你冲回电梯，疯狂按 1。数字缓缓下降：14、13、12……1。', '门开，你跌出一楼大堂。电梯门关上，数字停在 1，再没动过。', '你辞了夜班。但每次经过电梯，你都能听见 14 楼传来轻轻的、按门铃的声音。'], ending: 'back', rank: 'B' },
        corridor: { ch: '终局', title: '结局 · 第十四层', text: ['你走进走廊，所有门牌都是 14。每扇门后都有人在低声数数。', '尽头那扇门半开着，里面是一间保安室，桌上摊着巡检表——你今晚填的那一页。', '你坐下来，接过对讲机。现在，轮到你在这里，等下一个走进电梯的人。'], ending: 'fourteen', rank: 'D' }
      }
    }
  };

  // ============ 引擎 ============
  var LS_KEY = 'xv_nights_save_v1', ENDINGS_KEY = 'xv_nights_endings_v1';
  function $(id) { return document.getElementById(id); }
  function esc(s) { return window.XVEscape ? window.XVEscape(s) : String(s == null ? '' : s).replace(/[&<>"']/g, function (c) { return ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' })[c]; }); }
  function toast(m, t) { if (window.XVToast) window.XVToast(m, t || 'info'); }
  function hash(s) { var h = 0; for (var i = 0; i < s.length; i++) { h = ((h << 5) - h + s.charCodeAt(i)) | 0; } return Math.abs(h); }

  var state = { sid: null, node: null, san: 100, time: 0, items: [], visited: [], typing: false };

  function story() { return STORIES[state.sid]; }
  function save() { try { localStorage.setItem(LS_KEY, JSON.stringify(state)); } catch (e) {} }
  function loadSave() { try { return JSON.parse(localStorage.getItem(LS_KEY) || 'null'); } catch (e) { return null; } }
  function getEndings() { try { return JSON.parse(localStorage.getItem(ENDINGS_KEY) || '{}'); } catch (e) { return {}; } }
  function addEnding(key, rank) { var e = getEndings(); if (!e[key]) e[key] = rank; try { localStorage.setItem(ENDINGS_KEY, JSON.stringify(e)); } catch (x) {} }

  function renderMenu() {
    var el = $('nsMenu'); if (!el) return;
    var ends = getEndings();
    el.innerHTML = Object.keys(STORIES).map(function (k) {
      var s = STORIES[k];
      var cnt = Object.keys(s.nodes).filter(function (n) { return s.nodes[n].ending && ends[k + ':' + s.nodes[n].ending]; }).length;
      var total = Object.keys(s.nodes).filter(function (n) { return s.nodes[n].ending; }).length;
      return '<div class="ns-story' + (state.sid === k ? ' sel' : '') + '" data-s="' + k + '"><div class="ns-ic">' + s.icon + '</div><h3>' + esc(s.name) + '</h3><small>' + esc(s.tag) + '</small><div class="ns-prog">结局 ' + cnt + '/' + total + '</div></div>';
    }).join('');
    el.querySelectorAll('.ns-story').forEach(function (d) { d.onclick = function () { chooseStory(d.getAttribute('data-s')); }; });
  }
  function chooseStory(sid) {
    state.sid = sid; state.node = STORIES[sid].start; state.san = 100; state.time = 0; state.items = []; state.visited = [];
    save(); renderMenu(); showIntro();
  }
  function showIntro() {
    var s = story();
    $('nsStage').style.display = 'block';
    var art = window.XVVisual ? '<div class="ns-hero-art">' + window.XVVisual.scene(state.sid, state.sid) + '</div>' : '';
    $('nsBody').innerHTML = art + '<div class="ns-intro"><div class="ns-intro-ic">' + s.icon + '</div><h2>' + esc(s.name) + ' <span>' + esc(s.en) + '</span></h2><p>' + esc(s.intro) + '</p>' +
      '<div class="ns-intro-meta">理智 100 · 道具 ' + Object.keys(s.items).length + ' 种 · 多结局 · 程序化动态场景</div>' +
      '<button class="ns-btn" id="nsBegin">进入值夜 →</button></div>';
    $('nsBegin').onclick = function () { render(); };
  }
  function has(item) { return state.items.indexOf(item) >= 0; }
  function typeText(el, lines, done) {
    var full = lines.join('\n'), i = 0; state.typing = true;
    el.textContent = ''; el.classList.add('typing');
    var timer = setInterval(function () {
      i += 2; el.textContent = full.slice(0, i); el.scrollTop = el.scrollHeight;
      if (i >= full.length) { clearInterval(timer); el.classList.remove('typing'); el.textContent = full; state.typing = false; done && done(); }
    }, 12);
    el.onclick = function () { clearInterval(timer); el.textContent = full; el.classList.remove('typing'); state.typing = false; };
  }
  function render() {
    var s = story(), n = s.nodes[state.node];
    if (!n) { render(); return; }
    if (n.ending) { renderEnding(n); return; }
    state.visited.push(state.node); save();
    $('nsHud').innerHTML = '<span>剧本 <b>' + esc(s.name) + '</b></span><span>理智 <b>' + state.san + '</b></span>' +
      '<span class="ns-san"><i style="width:' + Math.max(0, state.san) + '%"></i></span>' +
      '<span>道具 <b>' + state.items.length + '</b></span><span>进度 <b>' + state.visited.length + '</b></span>';
    var itemsHtml = state.items.map(function (k) { var it = s.items[k]; return '<span class="ns-item" title="' + esc(it.d) + '">' + esc(it.n) + '</span>'; }).join('');
    $('nsBody').innerHTML = '<div class="ns-scene"><div class="ns-chap">' + esc(n.ch) + '</div><div class="ns-title">' + esc(n.title) + '</div>' +
      '<div class="ns-text" id="nsText"></div><div class="ns-items">' + (itemsHtml || '<span style="opacity:.4">（暂无道具）</span>') + '</div>' +
      '<div class="ns-choices" id="nsChoices"></div></div>';
    typeText($('nsText'), n.text);
    setTimeout(function () { renderChoices(n); }, Math.min(1400, n.text.join('').length * 12 + 200));
  }
  function renderChoices(n) {
    var box = $('nsChoices'); if (!box) return; box.innerHTML = '';
    n.choices.forEach(function (c, i) {
      var locked = c.need && !has(c.need);
      var b = document.createElement('button'); b.className = 'ns-choice' + (locked ? ' locked' : '');
      var needTxt = c.need ? ' [需：' + esc(story().items[c.need].n) + ']' : '';
      var sanTxt = c.san ? ' <span class="' + (c.san < 0 ? 'neg' : 'pos') + '">' + (c.san < 0 ? '' : '+') + c.san + '理智</span>' : '';
      b.innerHTML = '<span class="ns-num">' + String.fromCharCode(65 + i) + '</span><span class="ns-ct">' + esc(c.t) + needTxt + sanTxt + '</span>';
      if (locked) { b.disabled = true; }
      else b.onclick = function () { pick(c); };
      box.appendChild(b);
    });
  }
  function pick(c) {
    if (c.san) state.san += c.san;
    if (c.time) state.time += c.time;
    if (c.add) c.add.forEach(function (it) { if (!has(it)) state.items.push(it); });
    state.node = c.to; save();
    if (state.san <= 0) { state.node = findSanEnding(); toast('理智归零，帷幕吞噬了你', 'error'); }
    render();
  }
  function findSanEnding() {
    var s = story();
    for (var k in s.nodes) { if (s.nodes[k].ending && (s.nodes[k].rank === 'D')) return k; }
    for (var k2 in s.nodes) { if (s.nodes[k2].ending) return k2; }
    return state.node;
  }
  function renderEnding(n) {
    addEnding(state.sid + ':' + n.ending, n.rank);
    var rankName = { A: '完美收容', B: '稳定归档', C: '勉强幸存', D: '同化/失效' }[n.rank] || '未知';
    $('nsHud').innerHTML = '<span>剧本 <b>' + esc(story().name) + '</b></span><span>结局 <b>' + esc(n.ending) + '</b></span>';
    $('nsBody').innerHTML = '<div class="ns-end"><div class="ns-end-code">ENDING · ' + esc(n.ending.toUpperCase()) + '</div>' +
      '<h2>' + esc(n.title) + '</h2><div class="ns-rank rank-' + n.rank + '">' + rankName + ' · ' + n.rank + ' 级</div>' +
      '<div class="ns-end-text">' + n.text.map(function (p) { return '<p>' + esc(p) + '</p>'; }).join('') + '</div>' +
      '<div class="ns-end-stats">理智 ' + state.san + ' · 收集道具 ' + state.items.length + ' · 经历 ' + state.visited.length + ' 个节点</div>' +
      '<div class="ns-btns"><button class="ns-btn" id="nsAgain">重玩本剧本</button><button class="ns-btn ghost" id="nsOther">换一个剧本</button><button class="ns-btn ghost" id="nsShare">分享结局</button></div></div>';
    $('nsAgain').onclick = function () { chooseStory(state.sid); };
    $('nsOther').onclick = function () { $('nsStage').style.display = 'none'; renderMenu(); };
    $('nsShare').onclick = function () {
      var txt = '【玄帷·夜班宇宙】我在《' + story().name + '》达成了结局「' + n.title + '」（' + rankName + ' ' + n.rank + '）。记录，是唯一的收容。';
      if (navigator.clipboard) navigator.clipboard.writeText(txt).then(function () { toast('结局已复制，可分享给好友', 'success'); });
      else toast(txt, 'info');
    };
    // 云端积分：结局等级换算分数
    if (window.XVGame) {
      var pts = ({ A: 500, B: 350, C: 200, D: 100 })[n.rank] || 100;
      window.XVGame.score('night_' + state.sid, pts, story().name + '·' + n.ending).catch(function () {});
    }
    renderMenu();
  }

  function init() {
    if (!$('nsMenu')) return;
    renderMenu();
    var sv = loadSave();
    if (sv && sv.sid && STORIES[sv.sid]) {
      // 有存档：显示"继续"入口
      var cont = $('nsContinue'); if (cont) { cont.style.display = 'block'; cont.onclick = function () { state = sv; renderMenu(); if (story().nodes[state.node] && story().nodes[state.node].ending) renderEnding(story().nodes[state.node]); else render(); }; }
    }
  }
  window.XVNights = { STORIES: STORIES, init: init };
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init); else init();
})();
