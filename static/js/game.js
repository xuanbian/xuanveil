/* 玄帷 · 互动叙事游戏《收容失效 · 夜班 / NIGHT SHIFT》
   - 6 个结局 · 5 个章节 · 理智值 / 道具 / 时间 系统
   - 分支剧情与玄帷世界观五层现实联动
   - 进度自动存档（localStorage），结局图鉴收集
   作者署名：玄编 */
(function () {
  'use strict';

  var ITEMS = {
    badge: { n: '工牌', d: '灰塔地下三层夜班观察员工牌，照片上的人有点不像你。' },
    redpen: { n: '红笔', d: '编纂部专用红笔。用它写下的字，会被档案系统默认采信。' },
    talisman: { n: '黄符', d: '玄枢界旧符，朱砂写着「敕令」。贴在镜面上或许有用。' },
    coin: { n: '铜钱', d: '一枚无字铜钱，边缘磨得发亮。抛起不落，即为有「东西」在。' },
    tape: { n: '磁带', d: '一盘无标签磁带，标签槽里用铅笔划着「03:33」。' },
    copy: { n: '档案抄本', d: '你亲手抄下的《第 003 号观察记录》，字迹是你的，内容却不是。' },
    stamp: { n: '公章', d: '基建局遗留的「已受理」章，不需要印泥。' },
    torch: { n: '手电', d: '老周留下的手电，电量只够撑到四点。' },
    mirror: { n: '铜镜', d: '从玄枢界档案里取出的铜镜，镜面朝下。' }
  };

  var NODES = {
    /* ---------------- 序章 · 23:00 ---------------- */
    start: {
      ch: '序章 · 交接班', title: '23:00 · 灰塔地下三层',
      text: [
        '你在灰塔地下三层值班室签下名字。老周把一串钥匙推过来，没抬头。',
        '「三条规矩。」他说，「走廊灯灭的时候，原地站好，别跑。对讲机里要是有人叫你的小名——立刻拔电源。还有，收到你自己签名的调令，第一时间上报。」',
        '他顿了顿，补了一句：「今晚不太平。三点三十三分，别照镜子。」',
        '老周走后，值班室的挂钟指向 23:05。离交班还有五个小时。'
      ],
      choices: [
        { t: '先去巡一遍 A 区走廊', to: 'patrol', time: 20, san: -3, fx: 'door' },
        { t: '留在值班室翻档案柜', to: 'readfile', time: 20, fx: 'unlock' },
        { t: '盯着十二格监控屏幕', to: 'cctv', time: 15 }
      ]
    },

    /* ---------------- 第一章：巡查 ---------------- */
    patrol: {
      ch: '第一章 · 走廊', title: '23:25 · A 区走廊',
      text: [
        '走廊的日光灯每隔六秒闪一次。收容间的门牌从 B-1 排到 B-12，唯独 B-7 的门虚掩着，门缝里透出一点暖黄的光。',
        '你记得交接表上写着：B-7 空置。',
        '门内有声音，很轻，像有人在数数：「……七十一，七十二，七十三……」数到七十七就停一下，再从头开始。'
      ],
      choices: [
        { t: '推门进去看看', to: 'b7', time: 15, san: -12, fx: 'door' },
        { t: '把门关严，贴上封条', to: 'seal', time: 15, san: 4, fx: 'click' },
        { t: '装作没听见，退回值班室', to: 'backroom', time: 20, san: -4 }
      ]
    },
    b7: {
      ch: '第一章 · B-7', title: '23:40 · 收容间 B-7',
      text: [
        '房间里只有一把椅子，椅子上坐着一个穿旧式长衫的纸人，脸是空白的。',
        '你一进门，数数声停了。纸人慢慢抬起头——它没有脸，但你知道它在「看」你。',
        '墙角的桌上放着一盘磁带和一枚铜钱。纸人的手抬起来，指向磁带，又指向你胸前的工牌。'
      ],
      choices: [
        { t: '拿走磁带和铜钱，退出房间', to: 'backroom', time: 10, san: -6, add: ['tape', 'coin'], fx: 'unlock' },
        { t: '把工牌摘下来，放在它手里', to: 'b7_badge', time: 10, san: -15, fx: 'glitch' },
        { t: '什么都不拿，立刻关门离开', to: 'seal', time: 5, san: -4 }
      ]
    },
    b7_badge: {
      ch: '第一章 · B-7', title: '23:45 · 它收下了',
      text: [
        '纸人接过工牌，端详了很久——用一张没有五官的脸。',
        '然后它把工牌别在自己胸前，站起身，朝门口走去。经过你身边时，你听见它用你的声音说：「今晚我替你值班。」',
        '你伸手去拦，指尖穿过它的身体，像穿过一页湿掉的纸。'
      ],
      choices: [
        { t: '追出去', to: 'lost_badge', time: 10, san: -10, fx: 'whoosh' },
        { t: '先回值班室，再想办法', to: 'backroom_nobadge', time: 15, san: -6 }
      ]
    },
    lost_badge: {
      ch: '第一章 · 走廊', title: '23:55 · 走廊尽头',
      text: [
        '走廊尽头只剩一张空白工牌，落在 B-7 门口，照片的位置是一个淡淡的人形空白。',
        '灯又闪了一下。你发现自己的倒影在消防栓的玻璃上慢了半拍才跟上。',
        '没有工牌，你进不了任何一道门——但门似乎都对你开着。'
      ],
      choices: [
        { t: '捡起空白工牌，先回值班室', to: 'backroom_nobadge', time: 10, san: -5, add: ['coin'] }
      ]
    },
    seal: {
      ch: '第一章 · 封条', title: '23:45 · B-7 门外',
      text: [
        '你关上门，用值班室带来的封条交叉贴好。数数声没有停，只是变得闷闷的，像隔了一层水。',
        '封条上印着灰塔的规程：「未经编纂部批准，不得开启。」',
        '你退后两步，忽然注意到封条下方有一行小字，是手写的：「谢谢。它也这样关过我。」'
      ],
      choices: [
        { t: '把这句话记在本子上，回值班室', to: 'backroom', time: 15, san: 2 },
        { t: '撕掉封条，进去问个明白', to: 'b7', time: 10, san: -8 }
      ]
    },

    /* ---------------- 第一章：档案柜 ---------------- */
    readfile: {
      ch: '第一章 · 档案柜', title: '23:30 · 值班室',
      text: [
        '值班室的档案柜没上锁。你抽出第三层最里侧的文件夹——里面夹着一份没有编号的档案。',
        '标题是打印体：《关于夜班观察员（本班次）的第 003 号观察记录》。',
        '日期栏写着：明天。',
        '你翻到正文第一页，上面记录了你今晚二十三点的每一个动作，包括你正在读这份档案。'
      ],
      choices: [
        { t: '继续往下读', to: 'self_file', time: 20, san: -14, fx: 'glitch' },
        { t: '拿出红笔，把关键内容抄下来', to: 'logit', time: 25, san: -6, add: ['redpen', 'copy'], fx: 'unlock' },
        { t: '合上档案，放回原处', to: 'backroom', time: 10, san: -3 }
      ]
    },
    self_file: {
      ch: '第一章 · 观察记录', title: '23:55 · 第 003 号观察记录',
      text: [
        '记录一共十一页。前七页是你今晚的行动。',
        '第八页写着：「对象将于 03:33 在洗手间镜前发现收容失效。」',
        '第九页只有一行字，字迹和你的签名一模一样：「我同意被归档。」',
        '你翻到最后一页，那里贴着一张照片：你坐在值班室里，正低头读这份档案。照片的拍摄时间是此刻。'
      ],
      choices: [
        { t: '把档案锁回柜子，假装没看过', to: 'backroom', time: 10, san: -8 },
        { t: '撕下最后一页照片，塞进口袋', to: 'backroom', time: 10, san: -6, add: ['copy'] }
      ]
    },
    logit: {
      ch: '第一章 · 抄本', title: '23:55 · 红笔',
      text: [
        '红笔落在纸上的声音很轻，像有什么东西在很远的地方应了一声。',
        '你抄下第七页的最后一句话：「对象若能写下自己的结局，则结局可被改写。」',
        '抄完最后一笔，档案柜里的原件悄悄合上了——像有人替你合上了它。'
      ],
      choices: [
        { t: '收好抄本，回到座位', to: 'backroom', time: 10, san: 2 }
      ]
    },

    /* ---------------- 第一章：监控 ---------------- */
    cctv: {
      ch: '第一章 · 监控墙', title: '23:20 · 十二格画面',
      text: [
        '十二格画面有一半是雪花。第三格是电梯，第五格是 B 区走廊，第七格——',
        '第七格里是这间值班室。镜头里的你坐在椅子上，背后是同一面挂钟。',
        '而你现在，正站在监控墙前。屏幕里的那个你，慢慢地抬起了头。'
      ],
      choices: [
        { t: '立刻拔掉七号画面的电源', to: 'cutcam', time: 10, san: -5, fx: 'click' },
        { t: '和屏幕里的自己对视', to: 'stare', time: 15, san: -18, fx: 'glitch' },
        { t: '打开广播，呼叫老周', to: 'radio', time: 15, san: -3 }
      ]
    },
    cutcam: {
      ch: '第一章 · 黑屏', title: '23:35 · 七号画面',
      text: [
        '屏幕黑了。你松了口气，回头看向监控墙——',
        '其他十一格画面还在，每一格里都多了一个人影，站在镜头角落，朝值班室的方向看。',
        '只有七号画面是干净的黑色。你决定暂时不去想它为什么干净。'
      ],
      choices: [
        { t: '坐回椅子，假装一切正常', to: 'backroom', time: 15, san: -4 }
      ]
    },
    stare: {
      ch: '第一章 · 对视', title: '23:35 · 十一秒',
      text: [
        '你数到第十一秒的时候，屏幕里的你终于把头抬到了底。',
        '它的脸和你一模一样，除了嘴角——它在笑，而你没有。',
        '它抬起手，指了指屏幕右下角的时间，又指了指你身后的挂钟。两个时间差了整整四个小时。'
      ],
      choices: [
        { t: '移开视线，深呼吸，坐回椅子', to: 'backroom', time: 15, san: -8, add: ['mirror'] },
        { t: '砸碎七号画面', to: 'backroom', time: 15, san: -6, fx: 'glitch' }
      ]
    },
    radio: {
      ch: '第一章 · 广播', title: '23:35 · 频道 3',
      text: [
        '电流声之后，老周的声音传出来，疲惫又熟悉：「别在监控室待太久，回椅子上去。」',
        '你正要回答，忽然想起交接时他说过——他今晚请假，根本不在塔里。',
        '「……小X，」广播里的声音轻轻叫出你的小名，「你怎么不应我？」'
      ],
      choices: [
        { t: '立刻切断广播电源', to: 'cutpower', time: 10, san: -6, fx: 'click' },
        { t: '回一句「我在」', to: 'answer_bad', time: 10, san: -15, fx: 'glitch' }
      ]
    },
    cutpower: {
      ch: '第一章 · 断电', title: '23:45 · 对讲机',
      text: [
        '你拔掉广播电源。值班室安静下来，只有挂钟的秒针在走。',
        '桌上那台老式对讲机却自己亮起了绿灯，沙沙作响。你这才发现——刚才的声音，是从对讲机里出来的，而广播电源根本没接通。',
        '你伸手拔掉对讲机的电池，绿灯灭了。过了一会儿，它又亮了。'
      ],
      choices: [
        { t: '把对讲机扣在抽屉里，回到座位', to: 'backroom', time: 15, san: -3, set: { radio_dead: true } }
      ]
    },
    answer_bad: {
      ch: '第一章 · 应答', title: '23:45 · 你应了',
      text: [
        '「我在。」两个字出口的瞬间，走廊里所有的收容间门同时轻轻响了一声，像有很多东西一起松了口气。',
        '广播里的老周笑了：「好，你应了。那今晚就算你当班了。」',
        '你低头看见自己的手背上，慢慢浮出一个编号：A-000。'
      ],
      choices: [
        { t: '捂住手背，冲回椅子', to: 'backroom', time: 15, san: -10, set: { marked: true } }
      ]
    },

    /* ---------------- 第二章 · 00:30 熄灯 ---------------- */
    backroom: {
      ch: '第二章 · 值班室', title: '00:30 · 灯灭了',
      text: [
        '挂钟走过 00:30，值班室的日光灯毫无预兆地熄灭，整层楼陷入黑暗。',
        '黑暗里有脚步声，从走廊那头一步一步走近，停在值班室门外。',
        '老周的第一条规矩在你脑子里响起来：走廊灯灭的时候，原地站好，别跑。',
        '门把手，在慢慢转动。'
      ],
      choices: [
        { t: '原地站好，屏住呼吸', to: 'still', time: 15, san: -5, fx: 'heartbeat' },
        { t: '蹲下躲进办公桌底', to: 'hide', time: 15, san: -10, fx: 'heartbeat' },
        { t: '冲向门口，先发制人', to: 'run_bad', time: 10, san: -18, fx: 'door' }
      ]
    },
    backroom_nobadge: {
      ch: '第二章 · 值班室', title: '00:30 · 灯灭了',
      text: [
        '你回到值班室时，椅子已经被人坐过了——坐垫上还留着体温。',
        '挂钟走过 00:30，灯灭了。门外有脚步声靠近。你摸黑抓住桌角——手边只有老周留下的手电和一枚铜钱。',
        '门把手在慢慢转动。你没有工牌，门外的东西可能因此认不出你。'
      ],
      choices: [
        { t: '打开手电，照向门口', to: 'torch_door', time: 10, san: -8, add: ['torch'], fx: 'click' },
        { t: '原地站好，屏住呼吸', to: 'still', time: 15, san: -8, fx: 'heartbeat' },
        { t: '把铜钱抛起来，看它落不落', to: 'coin_toss', time: 15, san: -4, fx: 'whoosh' }
      ]
    },
    torch_door: {
      ch: '第二章 · 手电', title: '00:40 · 光柱',
      text: [
        '光柱打在门上。门把手停住了。',
        '手电的光圈里，门板上密密麻麻写满了同一个名字——你自己的名字，从门框一直写到底部，最下面一行还是湿润的朱砂。',
        '门外安静了几秒，然后传来一个很轻的声音：「认错了。你不是这一班的。」脚步声远去了。'
      ],
      choices: [
        { t: '关掉手电，等灯亮', to: 'still', time: 20, san: 2, set: { passed: true } }
      ]
    },
    coin_toss: {
      ch: '第二章 · 铜钱', title: '00:40 · 不落',
      text: [
        '铜钱离开指尖，没有落回地面——它悬在半空，缓缓旋转，把你和门之间那一小片空气照出一圈暗金色的光。',
        '门外的脚步声停住，转而走向了别处。',
        '铜钱落回你掌心，边缘多了一道新磨出的痕迹。你听见走廊里有人在数数，数到七十七，又从头开始。'
      ],
      choices: [
        { t: '握紧铜钱，等灯亮', to: 'still', time: 20, san: 4, set: { passed: true } }
      ]
    },
    still: {
      ch: '第二章 · 站立', title: '00:55 · 灯亮了',
      text: [
        '你站在原地，连呼吸都放轻。门开了，又合上。有什么东西绕着值班室走了一圈，在你身后停了很久，最后带着一点失望的意味离开了。',
        '灯重新亮起时，挂钟指向 01:10。你发现自己后背全湿了，但还活着。',
        '桌上多了一张纸，是从门缝底下塞进来的：《收容失效处置申请表（基建局 · 甲种）》。'
      ],
      choices: [
        { t: '拿起表格，逐项填写', to: 'form', time: 10 }
      ]
    },
    hide: {
      ch: '第二章 · 桌底', title: '00:55 · 桌底',
      text: [
        '你缩进桌底。门开了，一双穿着旧制服的脚走进来，在值班室里站定。',
        '那双脚没有找任何东西，只是站在你面前，很久。然后你听见头顶传来翻纸的声音。',
        '「观察记录……漏了一栏。」那个声音说，「『对象躲藏时是否被发现』——这一栏，我替你填了『否』。」'
      ],
      choices: [
        { t: '趁它离开后爬出来', to: 'form', time: 15, san: -6, set: { watched: true } }
      ]
    },
    run_bad: {
      ch: '第二章 · 奔跑', title: '00:45 · 你跑了',
      text: [
        '老周说过别跑。你拉开门，一头撞进走廊的黑暗里。',
        '黑暗里全是门。每一扇门后都有东西在敲，节奏和你的心跳一模一样。你跑了很久，直到撞上一个人——是你自己。',
        '「跑什么。」另一个你说，「我们本来就在同一个班上。」'
      ],
      choices: [
        { t: '推开它，继续跑回值班室', to: 'backroom', time: 25, san: -15, set: { saw_double: true }, fx: 'glitch' }
      ]
    },

    /* ---------------- 第三章 · 01:30 公文 ---------------- */
    form: {
      ch: '第三章 · 公文', title: '01:30 · 申请表',
      text: [
        '表格用的是基建局标准格式，共九栏。前八栏你都能填：姓名、班次、时间、异常编号。',
        '第九栏印着一行黑体字：「申请人本人是否属于本次收容失效事件中的『异常』？请勾选。」',
        '选项只有两个：□ 是　□ 否。',
        '表格右下角已经盖好了一枚「已受理」的章——可你还没有提交。'
      ],
      choices: [
        { t: '勾选「否」', to: 'form_no', time: 15 },
        { t: '勾选「是」', to: 'form_yes', time: 15, san: -6 },
        { t: '不勾选，翻到表格背面看看', to: 'form_back', time: 20, san: -4, add: ['stamp'] }
      ]
    },
    form_no: {
      ch: '第三章 · 否', title: '01:45 · 墨迹',
      text: [
        '你在「否」上打了勾。笔迹干得很快。',
        '几秒后，表格上的墨迹像活了一样重新流动，把勾从「否」移到了「是」。',
        '表格下方缓缓浮现一行回执：「申请人否认身份，视为异常拟态。已转交编纂部复核。」'
      ],
      choices: [
        { t: '把表格揉掉，丢进碎纸机', to: 'form_after', time: 15, san: -10, fx: 'glitch' }
      ]
    },
    form_yes: {
      ch: '第三章 · 是', title: '01:45 · 受理',
      text: [
        '你在「是」上打了勾。',
        '「已受理。」表格自己发出一声轻响，像盖章，「编号 A-000。请于 03:33 前到收容间 B-7 报到。」',
        '你盯着那行字，忽然明白了一件事：这份表格真正想问的，从来不是你「是不是」，而是你「填不填」。'
      ],
      choices: [
        { t: '把表格撕成两半', to: 'form_after', time: 15, san: -4, set: { accepted: true } },
        { t: '收好表格，按它说的做', to: 'form_after', time: 15, san: -10, set: { accepted: true, compliant: true } }
      ]
    },
    form_back: {
      ch: '第三章 · 表格背面', title: '01:50 · 小字',
      text: [
        '表格背面印着一行小字：「若申请人对身份存疑，可持本表至编纂部窗口 7 号。经办人：玄帷。」',
        '你翻回正面，发现表格夹着一张空白的「编纂授权书」，底下还压着一枚公章——章面刻着「已受理」，边缘却是温热的。',
        '窗外的走廊里，传来打字机的声音，一下，一下，很稳。'
      ],
      choices: [
        { t: '收下公章与授权书', to: 'form_after', time: 15, san: 2, set: { editor_path: true } }
      ]
    },
    form_after: {
      ch: '第三章 · 02:30', title: '02:30 · 更衣室',
      text: [
        '你抓起工牌走向洗手间，想用冷水洗把脸。',
        '走廊尽头的更衣室里传来水声。你推门进去，镜子上蒙着一层雾，雾上有人用手指写了四个字：',
        '「别照镜子。」',
        '挂钟指向 02:30。距离 03:33 还有一小时。'
      ],
      choices: [
        { t: '退回走廊，去档案室找铜镜', to: 'mirror_room', time: 25, san: -4, add: ['mirror'] },
        { t: '撕下墙上的黄符，贴在镜面上', to: 'mirror_room', time: 20, san: 2, add: ['talisman'] },
        { t: '直接去天台透气', to: 'rooftop', time: 25, san: -6 }
      ]
    },

    /* ---------------- 第四章 · 03:33 ---------------- */
    mirror_room: {
      ch: '第四章 · 镜渊', title: '03:33 · 洗手间',
      text: [
        '挂钟的指针重合在 03:33。整层楼的灯同时灭了一秒，又同时亮起。',
        '洗手间的镜子里，站着另一个你。它穿着你的衣服，胸前别着工牌，手里已经握好了出门的钥匙。',
        '它先开口了，声音从镜子里面传出来，有点闷：「别紧张。我只是比你早到四个小时。」'
      ],
      choices: [
        { t: '问它：「我是什么？」', to: 'mirror_talk', time: 10, san: -6 },
        { t: '一拳砸向镜子', to: 'mirror_break', time: 5, san: -12, fx: 'glitch' },
        { t: '把铜镜举到它面前', to: 'mirror_bind', time: 10, need: 'mirror', san: 2, fx: 'unlock' },
        { t: '把黄符按在镜面上', to: 'mirror_bind2', time: 10, need: 'talisman', san: 4, fx: 'unlock' },
        { t: '让开位置，让它替你走出去', to: 'ending_swap', time: 30, san: -10 }
      ]
    },
    mirror_talk: {
      ch: '第四章 · 镜渊', title: '03:35 · 对话',
      text: [
        '「你是什么？」你问。',
        '镜子里的你歪了歪头：「我是你今晚本来该成为的样子。你每做一个选择，我就在这边替你记一笔。」',
        '它举起手里的钥匙：「现在轮到你选了。是你走出去，还是我走出去？或者——」它指了指你口袋里的东西，「你还有第三种写法。」'
      ],
      choices: [
        { t: '用红笔在镜面上写下「归档」', to: 'ending_author', time: 15, need: 'redpen', need2: 'copy', san: 6, fx: 'unlock' },
        { t: '砸碎镜子', to: 'mirror_break', time: 5, san: -10, fx: 'glitch' },
        { t: '让它替你走出去', to: 'ending_swap', time: 30, san: -8 }
      ]
    },
    mirror_break: {
      ch: '第四章 · 碎片', title: '03:40 · 镜子碎了',
      text: [
        '镜子碎了。碎片散了一地，每一片里都有一个你在看着你。',
        '收容警报终于在头顶响起来，红光把走廊染成血色。你听见广播在重复：「B-7 收容失效，请当班人员立刻撤离至天台。」',
        '你踩过碎片往外跑，每一片碎片里的你都没有动。'
      ],
      choices: [
        { t: '冲上天台', to: 'rooftop', time: 15, san: -6, set: { alarm: true }, fx: 'whoosh' }
      ]
    },
    mirror_bind: {
      ch: '第四章 · 铜镜', title: '03:36 · 镜中镜',
      text: [
        '你把铜镜举到镜子前。两面镜子互相映照，无穷多个「你」向深处退去，越退越小。',
        '最深处的那一个突然不动了，它抬起头，用和你一样的眼睛看着你，然后朝你点了一下头。',
        '洗手间的镜面像水一样荡开，镜子里的那个你被吸进了铜镜，铜镜的镜面从此朝下，再也翻不过来。'
      ],
      choices: [
        { t: '收起铜镜，走向此刻唯一亮着的窗口', to: 'bureau_window', time: 15, san: 6, set: { bound: true } }
      ]
    },
    mirror_bind2: {
      ch: '第四章 · 黄符', title: '03:36 · 敕令',
      text: [
        '黄符贴上镜面的一瞬，朱砂字迹亮了起来。「敕令」两个字像烙铁一样压进玻璃。',
        '镜子里的你发出一声不甘的低吼，往后退去，身影迅速变淡。镜面上留下一行水汽写的字：「你赢了这一晚，不是每一晚。」',
        '走廊尽头的应急灯亮起，照出一扇平时不存在的门：基建局 · 窗口 7 号。'
      ],
      choices: [
        { t: '推开窗口 7 号的门', to: 'bureau_window', time: 15, san: 6, set: { bound: true } }
      ]
    },

    /* ---------------- 终章 · 04:00 ---------------- */
    rooftop: {
      ch: '终章 · 天台', title: '03:55 · 天台',
      text: [
        '你冲上天台。雨下得很大，城市的灯在脚下铺开，像一片安静的火。',
        '天台的门在身后自动合上。门牌上写着：「B-7 出口」——可 B-7 在一楼走廊，不在这里。',
        '你听见身后传来脚步声，还有人轻声数数的声音：「七十七，七十八……」',
        '离四点还有五分钟。'
      ],
      choices: [
        { t: '翻过栏杆，直接跳下去', to: 'ending_escape', time: 5, san: -10 },
        { t: '转身面对脚步声', to: 'ending_archive', time: 5, san: -5 },
        { t: '拿出红笔和抄本，就着雨写下这一夜', to: 'ending_author', time: 5, need: 'redpen', need2: 'copy', san: 8, fx: 'unlock' },
        { t: '把工牌扔下天台，自己留下来', to: 'ending_compliant', time: 5, need: 'badge', need2: 'stamp', san: 2 }
      ]
    },
    bureau_window: {
      ch: '终章 · 窗口 7', title: '03:50 · 行政服务中心 · 负一层',
      text: [
        '门后是一间只开了一个窗口的办事大厅。叫号屏上滚动着你的名字，前面没有一个人。',
        '窗口后坐着一个看不清面孔的办事员，声音温和而疲惫：「材料带齐了吗？」',
        '你手里有：一张填过的处置申请表、一枚「已受理」公章——也许还有你自己写下的那一夜。',
        '「最后问一次，」办事员说，「你要以什么身份离开这里？」'
      ],
      choices: [
        { t: '「我是今晚的当班编纂员，来归档这份失效事件。」', to: 'ending_author', time: 10, need: 'copy', need2: 'redpen', san: 8, fx: 'unlock' },
        { t: '「我是普通市民，我要回家。」', to: 'ending_compliant', time: 10, need: 'stamp', san: 0 },
        { t: '「我是异常 A-000，按规定报到。」', to: 'ending_archive', time: 10, san: -6 },
        { t: '把铜镜推到窗口前：「镜子里那个才是 A-000。」', to: 'ending_escape', time: 10, need: 'mirror', need2: 'bound', san: 2 }
      ]
    },

    /* ---------------- 结局 ---------------- */
    ending_compliant: {
      ending: {
        code: 'E-01', title: '合规 / COMPLIANT', rank: 'B 级 · 安稳的假象',
        text: [
          '04:00 整，你把盖好「已受理」的表格从窗口递进去。办事员点点头，在回执上盖了章。',
          '「手续齐全。恭喜你，转为正式编纂员。」',
          '你走出灰塔时天刚蒙蒙亮。新工牌发下来，照片上的人穿着你的制服，却长着一张陌生的脸。',
          '你盯着它看了很久，最后什么也没说——毕竟，一切流程都合规。'
        ]
      }
    },
    ending_archive: {
      ending: {
        code: 'E-02', title: '归档 / ARCHIVED', rank: 'C 级 · 成为条目',
        text: [
          '你转过身，数数的声音停在你面前。',
          '「七十九，」它说，「满了。」',
          '第二天的档案库里多了一份编号 A-000 的异常档案，收容措施只有一句话：每晚 23:00 至 04:00，安排一名观察员与其交谈，直至对方忘记自己的名字。',
          '档案的附注栏里，有人用红笔写了一行字：「他没有跑。他只是被写下来了。」'
        ]
      }
    },
    ending_swap: {
      ending: {
        code: 'E-03', title: '替身 / THE SWAP', rank: 'C 级 · 另一个你',
        text: [
          '你让开了位置。镜子里的你穿了过来，从你身边经过，带起一阵像纸页翻动的风。',
          '「辛苦了，」它说，「接下来交给我。」',
          '你走出灰塔，雨停了，城市照常运转。可当你打开手机相册，发现所有照片里那个笑着的人都不是你。',
          '你给母亲打电话，她在那头笑着说：「怎么声音怪怪的？下班记得买酱油。」——她没听出任何不对。'
        ]
      }
    },
    ending_escape: {
      ending: {
        code: 'E-04', title: '逃逸 / ESCAPE', rank: 'A 级 · 活着，但不对',
        text: [
          '你纵身翻过栏杆，落进雨里。失重感只持续了一瞬，下一刻你已经站在灰塔外面的马路上，浑身湿透，手里还攥着工牌。',
          '你回家了。你辞了职，换了城市，再也没有靠近过任何一栋没有窗户的大楼。',
          '只是每天凌晨 03:33，你都会在洗手间的镜子里，看见一个穿旧制服的人还坐在那间值班室里，替你上着那个永远下不了的班。',
          '他数到七十七，抬头朝你笑了一下。'
        ]
      }
    },
    ending_author: {
      ending: {
        code: 'E-00', title: '编纂者 / THE RECORDER', rank: 'S 级 · 真结局',
        text: [
          '你摊开抄本，用红笔在最后一页写下标题：《收容失效 · 夜班 · 第 003 号观察记录》。',
          '「收容措施：如实记录。」',
          '笔尖落下的瞬间，走廊的警报安静了。镜子里的你慢慢后退，数数的声音停在七十七，像被谁按下了暂停。',
          '04:00，晨光从灰塔气窗照进来。你在署名栏写下两个字——玄编。',
          '「记录，是唯一的收容。」',
          '从这一夜起，你没有再离开灰塔。你只是换了一张桌子，换了一支笔，开始为所有走不出夜晚的人，写他们的档案。',
          '——本档案已被收入玄帷开放档案库，欢迎每一位编纂者续写下一夜。'
        ]
      }
    },
    ending_zero: {
      ending: {
        code: 'E-XX', title: '沉默 / THE COUNTING', rank: 'D 级 · 理智归零',
        text: [
          '你听见自己在数数。七十七，七十七，七十七。',
          '值班室的灯又闪了一下。你忘记了自己为什么站在这里，也不记得门在哪边。',
          '第二天晚上，新的夜班观察员推开 B-7 的门，看见你坐在椅子上，脸上的五官已经淡得快要看不见。',
          '「……七十七，」你对他说，「轮到你了。」'
        ]
      }
    }
  };

  /* ---------------- 状态 ---------------- */
  var SAVE_KEY = 'xv_game_save', END_KEY = 'xv_game_endings';
  var state = null, typing = null, currentChoices = [], active = false;

  function freshState() {
    return { node: 'start', san: 100, time: 23 * 60 + 5, items: { badge: true }, flags: {}, log: [] };
  }
  function fmtTime(m) { m = m % 1440; var h = Math.floor(m / 60), mm = m % 60; return (h < 10 ? '0' : '') + h + ':' + (mm < 10 ? '0' : '') + mm; }
  function loadEndings() { try { return JSON.parse(localStorage.getItem(END_KEY) || '[]'); } catch (e) { return []; } }
  function saveEnding(code) { var a = loadEndings(); if (a.indexOf(code) < 0) { a.push(code); try { localStorage.setItem(END_KEY, JSON.stringify(a)); } catch (e) {} } }

  var el = {};
  function $(id) { return document.getElementById(id); }

  function boot() {
    el = {
      root: $('gameRoot'), stage: $('gameStage'), title: $('gameTitle'), hud: $('gameHud'), time: $('gTime'),
      chap: $('gChap'), sanBar: $('gSanBar'), sanNum: $('gSanNum'), items: $('gItems'), text: $('gText'),
      choices: $('gChoices'), log: $('gLog'), canvas: $('gameCanvas'), ending: $('gameEnding'),
      overlay: $('gameOverlay'), unlock: $('gUnlock'), foot: $('gFoot')
    };
    if (!el.root) return;
    buildOverlay();
    drawCanvas();
    if (window.XVaudio) { /* 进入游戏页面时提示音乐 */ }
  }

  function buildOverlay() {
    var endings = loadEndings();
    var hasSave = false;
    try { hasSave = !!localStorage.getItem(SAVE_KEY); } catch (e) {}
    el.overlay.innerHTML =
      '<div class="go-inner">' +
      '<div class="go-tag">灰塔 · 地下三层 · 夜班 23:00 — 04:00</div>' +
      '<h1 class="go-title">收容<em>失效</em></h1>' +
      '<div class="go-sub">CONTAINMENT BREACH · NIGHT SHIFT</div>' +
      '<p class="go-desc">你是灰塔地下三层的新任夜班观察员。三条规矩，五个小时，一个不该打开的收容间。<br>你写下的每一个选择，都会成为档案的一部分。</p>' +
      '<div class="go-btns">' +
      (hasSave ? '<button class="btn btn-filled" id="goContinue">继续夜班 →</button>' : '') +
      '<button class="btn ' + (hasSave ? '' : 'btn-filled') + '" id="goStart">' + (hasSave ? '重新开始' : '开始夜班 →') + '</button>' +
      '</div>' +
      '<div class="go-endings">已解锁结局 <b>' + endings.length + '</b> / 6</div>' +
      '<div class="go-tips">操作：点击选项 或 按数字键 1–5 · 进度自动保存 · 共有 6 个结局</div>' +
      '</div>';
    $('goStart').onclick = function () { startGame(true); };
    if ($('goContinue')) $('goContinue').onclick = function () { startGame(false); };
  }

  function startGame(reset) {
    if (reset) { state = freshState(); persist(); }
    else { try { state = JSON.parse(localStorage.getItem(SAVE_KEY)) || freshState(); } catch (e) { state = freshState(); } }
    el.overlay.style.display = 'none';
    el.root.classList.add('playing');
    active = true;
    if (window.XVaudio) { try { XVaudio.start(); } catch (e) {} }
    render(false);
  }

  function persist() { try { localStorage.setItem(SAVE_KEY, JSON.stringify(state)); } catch (e) {} }

  function render(entering) {
    var node = NODES[state.node] || NODES.start;
    el.time.textContent = fmtTime(state.time);
    el.chap.textContent = node.ch || '';
    el.sanNum.textContent = Math.max(0, state.san);
    var sanPct = Math.max(0, Math.min(100, state.san));
    el.sanBar.style.width = sanPct + '%';
    el.sanBar.style.background = sanPct > 60 ? 'linear-gradient(90deg,#3fbf7f,#8fd14f)' : (sanPct > 30 ? 'linear-gradient(90deg,#d99a2b,#e5c04a)' : 'linear-gradient(90deg,#b8272d,#e5343d)');
    el.sanBar.parentElement.classList.toggle('low', sanPct <= 30);
    /* 道具 */
    el.items.innerHTML = '';
    Object.keys(state.items).forEach(function (k) {
      if (!state.items[k] || !ITEMS[k]) return;
      var chip = document.createElement('span'); chip.className = 'g-item'; chip.textContent = ITEMS[k].n; chip.title = ITEMS[k].d;
      el.items.appendChild(chip);
    });

    /* 结局 */
    if (node.ending) { showEnding(node.ending); return; }
    el.ending.style.display = 'none';
    el.stage.style.display = 'block';

    /* 打字机 */
    var paras = node.text || [];
    el.text.innerHTML = '';
    el.choices.innerHTML = '';
    currentChoices = (node.choices || []).filter(function (c) { return (!c.need || state.items[c.need]) && (!c.need2 || state.items[c.need2]); });
    var full = paras.join('\n');
    var i = 0, paraIdx = 0, curP = null;
    if (typing) { clearInterval(typing); typing = null; }
    function flush() {
      if (typing) { clearInterval(typing); typing = null; }
      el.text.innerHTML = '';
      paras.forEach(function (p) { var d = document.createElement('p'); d.textContent = p; el.text.appendChild(d); });
      el.text.classList.remove('typing');
      showChoices();
    }
    paras.forEach(function (p) {
      if (paraIdx > 0) { var sp = document.createElement('div'); sp.className = 'g-gap'; el.text.appendChild(sp); }
      curP = document.createElement('p'); curP.textContent = ''; el.text.appendChild(curP); paraIdx++;
    });
    var ps = el.text.querySelectorAll('p'), pi = 0, ci = 0, tick = 0;
    el.text.classList.add('typing');
    el.text.onclick = flush;
    typing = setInterval(function () {
      if (pi >= paras.length) { flush(); return; }
      var src = paras[pi];
      if (ci >= src.length) { pi++; ci = 0; return; }
      var chunk = Math.min(src.length, ci + 2);
      ps[pi].textContent = src.slice(0, chunk);
      ci = chunk;
      tick++;
      if (tick % 6 === 0 && window.XVaudio) XVaudio.playSfx('type', 0.12);
      autoScroll();
    }, 22);
    setTimeout(function () { if (typing) el.text.onclick = flush; }, 10);
  }

  function autoScroll() {
    try { el.stage.scrollTop = el.stage.scrollHeight; } catch (e) {}
    try { window.scrollTo({ top: el.root.offsetTop + el.stage.scrollTop, behavior: 'auto' }); } catch (e) {}
  }

  function showChoices() {
    el.choices.innerHTML = '';
    if (!currentChoices.length) { el.choices.innerHTML = '<button class="g-choice" data-i="0">继续 →</button>'; currentChoices = [{ t: '继续', to: 'start' }]; }
    currentChoices.forEach(function (c, idx) {
      var b = document.createElement('button');
      b.className = 'g-choice' + (c.need ? ' g-choice-item' : '');
      b.innerHTML = '<span class="gc-num">' + (idx + 1) + '</span><span class="gc-t">' + escapeHtml(c.t) + '</span>' + (c.need ? '<span class="gc-need">需要 · ' + ITEMS[c.need].n + '</span>' : '') + (c.need2 ? '<span class="gc-need">+' + ITEMS[c.need2].n + '</span>' : '');
      b.onclick = function () { choose(c); };
      el.choices.appendChild(b);
    });
    setTimeout(function () { if (el.choices.firstChild) el.choices.firstChild.classList.add('ready'); }, 60);
  }

  function choose(c) {
    if (!active) return;
    if (window.XVaudio) { try { XVaudio.playSfx(c.fx || 'click', 0.5); } catch (e) {} }
    /* 数值结算 */
    state.time += (c.time || 0);
    state.san += (c.san || 0);
    (c.add || []).forEach(function (k) { state.items[k] = true; });
    (c.del || []).forEach(function (k) { delete state.items[k]; });
    if (c.set) Object.keys(c.set).forEach(function (k) { state.flags[k] = c.set[k]; });
    if (state.san <= 0) { state.san = 0; state.node = 'ending_zero'; }
    else state.node = c.to;
    persist();
    /* 低理智心跳 */
    if (state.san <= 35 && window.XVaudio) { try { XVaudio.playSfx('heartbeat', 0.6); } catch (e) {} }
    render(true);
    try { el.stage.scrollTop = 0; window.scrollTo({ top: Math.max(0, el.root.offsetTop - 40), behavior: 'smooth' }); } catch (e) {}
  }

  function showEnding(end) {
    active = false;
    el.stage.style.display = 'none';
    saveEnding(end.code);
    try { localStorage.removeItem(SAVE_KEY); } catch (e) {}
    var endings = loadEndings();
    el.ending.style.display = 'block';
    el.ending.innerHTML =
      '<div class="ge-code">' + escapeHtml(end.code) + ' · ENDING</div>' +
      '<h2 class="ge-title">' + escapeHtml(end.title) + '</h2>' +
      '<div class="ge-rank">' + escapeHtml(end.rank) + '</div>' +
      '<div class="ge-text">' + (end.text || []).map(function (p) { return '<p>' + escapeHtml(p) + '</p>'; }).join('') + '</div>' +
      '<div class="ge-stats">理智 SAN ' + state.san + ' · 交班时间 ' + fmtTime(state.time) + ' · 已解锁结局 ' + endings.length + ' / 6</div>' +
      '<div class="ge-btns">' +
      '<button class="btn btn-filled" id="geAgain">再值一班 / RETRY</button>' +
      '<a class="btn" href="/archive">去档案库看看 →</a>' +
      '<a class="btn btn-ghost" href="/submit">把这一夜写成档案 →</a>' +
      '</div>';
    $('geAgain').onclick = function () { state = freshState(); persist(); el.ending.style.display = 'none'; el.stage.style.display = 'block'; active = true; render(true); };
    try { el.ending.scrollIntoView({ behavior: 'smooth', block: 'center' }); } catch (e) {}
    if (window.XVaudio) { try { XVaudio.playSfx(end.code === 'E-00' ? 'unlock' : 'success', 0.6); } catch (e) {} }
    buildOverlay();
  }

  function escapeHtml(s) { return String(s == null ? '' : s).replace(/[&<>"']/g, function (c) { return ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' })[c]; }); }

  /* ---------------- Canvas 氛围背景 ---------------- */
  function drawCanvas() {
    var cv = el.canvas; if (!cv) return;
    var ctx = cv.getContext('2d'), W = 0, H = 0, dpr = Math.min(2, window.devicePixelRatio || 1);
    var drops = [], flick = 1, glitch = 0;
    function resize() {
      var r = cv.parentElement.getBoundingClientRect();
      W = cv.width = Math.max(320, Math.floor(r.width * dpr)); H = cv.height = Math.max(260, Math.floor(r.height * dpr));
      drops = []; for (var i = 0; i < 70; i++) drops.push({ x: Math.random() * W, y: Math.random() * H, v: (1.5 + Math.random() * 4) * dpr, l: (8 + Math.random() * 22) * dpr });
    }
    resize(); window.addEventListener('resize', resize);
    var last = 0;
    function loop(ts) {
      requestAnimationFrame(loop);
      if (ts - last < 33) return; last = ts;
      if (document.hidden) return;
      ctx.fillStyle = 'rgba(6,6,8,0.35)'; ctx.fillRect(0, 0, W, H);
      /* 顶灯呼吸 */
      flick += (Math.random() - 0.5) * 0.18; flick = Math.max(0.55, Math.min(1.25, flick));
      var g = ctx.createRadialGradient(W * 0.5, -H * 0.1, 10, W * 0.5, H * 0.15, Math.max(W, H) * 0.9);
      g.addColorStop(0, 'rgba(184,39,45,' + (0.16 * flick).toFixed(3) + ')');
      g.addColorStop(0.5, 'rgba(60,30,40,0.06)'); g.addColorStop(1, 'rgba(0,0,0,0)');
      ctx.fillStyle = g; ctx.fillRect(0, 0, W, H);
      /* 远处巨眼轮廓（极淡） */
      var t = ts / 1000, cx = W * 0.5, cy = H * 0.42;
      var open = 0.55 + 0.45 * Math.sin(t * 0.6);
      ctx.save(); ctx.translate(cx, cy); ctx.scale(1, open * 0.42);
      ctx.beginPath(); ctx.arc(0, 0, Math.min(W, H) * 0.24, 0, Math.PI * 2);
      ctx.strokeStyle = 'rgba(229,52,61,0.13)'; ctx.lineWidth = 2 * dpr; ctx.stroke();
      ctx.beginPath(); ctx.arc(0, 0, Math.min(W, H) * 0.09, 0, Math.PI * 2);
      ctx.fillStyle = 'rgba(229,52,61,0.10)'; ctx.fill(); ctx.restore();
      /* 雨 */
      ctx.strokeStyle = 'rgba(200,205,215,0.16)'; ctx.lineWidth = 1 * dpr;
      for (var i = 0; i < drops.length; i++) {
        var d = drops[i]; d.y += d.v; d.x -= d.v * 0.18;
        if (d.y > H) { d.y = -20; d.x = Math.random() * (W + 100); }
        ctx.beginPath(); ctx.moveTo(d.x, d.y); ctx.lineTo(d.x - 2 * dpr, d.y + d.l); ctx.stroke();
      }
      /* 故障条 */
      if (Math.random() < 0.02) glitch = 10;
      if (glitch > 0) {
        glitch--;
        var gy = Math.random() * H, gh = (6 + Math.random() * 22) * dpr;
        ctx.fillStyle = 'rgba(184,39,45,0.12)'; ctx.fillRect(Math.random() * 30, gy, W, gh);
      }
    }
    requestAnimationFrame(loop);
  }

  document.addEventListener('keydown', function (e) {
    if (!active) return;
    if (e.key >= '1' && e.key <= '5') {
      var idx = parseInt(e.key, 10) - 1;
      var btns = el.choices.querySelectorAll('.g-choice');
      if (btns[idx]) btns[idx].click();
    } else if (e.key === ' ' || e.key === 'Enter') {
      if (typing) { e.preventDefault(); if (el.text.onclick) el.text.onclick(); }
    }
  });

  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', boot); else boot();
})();
