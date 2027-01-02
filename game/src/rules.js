// All balance numbers and names live here.

export const TRIBES = {
  kacha: {
    name: 'คชา', title: 'เผ่าช้างศึก', color: '#c81e3a', ground: '#8bd450', tech: 'riding', unit: 'rider', stars: 10,
    desc: 'ชาวป่าฝนผู้ผูกมิตรกับช้าง เริ่มเกมพร้อมควาญช้างและเทคขี่สัตว์ ออกบุกได้ตั้งแต่ตาแรก',
    rate: { fruit: 1.5, animal: 1.3, crop: 1.3 }, cities: ['สุวรรณา', 'คชบุรี', 'งาช้าง', 'ทองคำ', 'บัวแดง', 'ศรีวัง', 'ไพรสน', 'นาคา', 'รัตนา', 'เวียงทอง'],
  },
  hemman: {
    name: 'เหมันต์', title: 'เผ่าหิมะ', color: '#2f74e0', ground: '#e9f1f6', tech: 'climbing', stars: 8,
    desc: 'นักรบเคราแดงแห่งแดนน้ำแข็ง ปีนเขาได้ตั้งแต่ต้น และมีแร่โลหะมาก',
    rate: { mountain: 1.2, metal: 1.5, animal: 1.3 }, cities: ['ฟรอสต์', 'เหมันตรา', 'ไอซ์การ์', 'หิมพาน', 'โนร์ดา', 'คริสตา', 'สโนว์ริน', 'วินเทอรา', 'กลาเซีย', 'หมีขาว'],
  },
  saharin: {
    name: 'ซาฮาริน', title: 'เผ่าทะเลทราย', color: '#f39a1d', ground: '#f0d48c', tech: 'organization', stars: 6,
    desc: 'ผู้สร้างพีระมิดกลางผืนทราย เริ่มด้วยเทคจัดระเบียบ เก็บผลไม้และปลูกพืชได้ไว',
    rate: { forest: 0.4, animal: 0.6, mountain: 0.6, crop: 1.4, fruit: 1.15 }, cities: ['ซาฮารา', 'อนูบ', 'โอเอซิส', 'ราเมส', 'เนฟรู', 'ไคโร', 'สฟิงซ์', 'อมุน', 'ทรายทอง', 'เมมฟา'],
  },
  hedprai: {
    name: 'เห็ดไพร', title: 'เผ่าป่าเห็ด', color: '#1f9476', ground: '#a9bf4a', tech: 'hunting', stars: 6,
    desc: 'ชาวเห็ดตัวจิ๋วกับกบยักษ์คู่ใจ เริ่มด้วยเทคล่าสัตว์ บ้านอยู่กลางป่าทึบ',
    rate: { forest: 1.4, mountain: 0.6, animal: .9 }, cities: ['มอสซี่', 'เห็ดหอม', 'สปอรา', 'ไมซี', 'โคนป่า', 'ชุ่มฝน', 'ใบเขียว', 'ทรัฟเฟิล', 'หมวกแดง', 'กบน้อย'],
  },
  takhon: {
    name: 'ตาโขน', title: 'เผ่าวิญญาณ', color: '#6d45b8', ground: '#a79bc9', tech: null, special: true, start: 'spirit', stars: 7,
    desc: 'กองทัพผีหน้ากากที่เก็บวิญญาณจากสนามรบมาใช้เป็นพลัง เดินทะลุทุกสิ่ง แต่พึ่งพื้นที่ป้องกันตัวไม่ได้',
    rate: {}, cities: ['ด่านซ้าย', 'หวดใหญ่', 'ปรโลก', 'เงาจันทร์', 'พรายน้ำ', 'หลอนลม', 'โขนดำ', 'ม่านหมอก', 'ดวงไฟ', 'คืนเพ็ญ'],
    skills: [
      ['ร่างทะลุ', 'ทุกยูนิตเดินผ่านป่า ภูเขา และแนวศัตรูโดยไม่ต้องหยุด แต่ไม่ได้โบนัสป้องกันจากป่าและภูเขา'],
      ['เก็บวิญญาณ', 'ได้ 1 วิญญาณเมื่อมียูนิตใดตายในระยะ 2 ช่องจากพวกเรา ไม่ว่าฝ่ายไหน'],
      ['เรียกภูต', 'ใช้ 3 วิญญาณ เรียกภูตรับใช้ข้างตัว อยู่ได้ 4 ตาและไม่กินที่ในเมือง'],
      ['หลอกหลอน', 'ใช้ 2 วิญญาณ ศัตรูในระยะ 2 ช่องขยับไม่ได้ในตาถัดไป และป้องกันเหลือครึ่งเดียว'],
      ['สิงร่าง', 'ศัตรูที่ถูกหมอผีสังหารจะลุกขึ้นมาเป็นภูตของเรา'],
    ],
  },
  phidip: {
    name: 'ผีดิบ', title: 'เผ่าผีดิบ', color: '#3b4957', ground: '#98a082', tech: null, special: true, stars: 4,
    desc: 'กองทัพคนตายจากสุสานโกธิก ทหารทุกตัวเป็นผีคนละชนิด ตายแล้วลุก กัดแล้วติด ยิ่งรบนานฝูงยิ่งใหญ่ แต่รักษาแผลช้า',
    rate: {}, cities: ['สุสานหลวง', 'ป่าช้า', 'โลงดำ', 'เถ้ากระดูก', 'ระฆังผี', 'จันทร์ดับ', 'หุบมรณะ', 'กะโหลกขาว', 'พลับพลึงแดง', 'นิทรา'],
    skills: [
      ['ลุกจากหลุม', 'ทหารที่ตายบนบกจะทิ้งหลุมศพไว้ แล้วลุกขึ้นมาด้วยเลือดครึ่งเดียวในตาถัดไป ได้ตัวละครั้ง ศัตรูยืนทับหลุมไว้ก็ลุกไม่ได้'],
      ['กัดติดเชื้อ', 'ศัตรูที่เราทำให้เจ็บจะติดเชื้อ เสียเลือด 1 ทุกตาจนกว่าจะพักฟื้น'],
      ['ซากคืนชีพ', 'ศัตรูที่ติดเชื้ออยู่แล้วถูกเราฆ่า จะลุกขึ้นมาเป็นผีคลานของเรา 4 ตา'],
      ['ดูดวิญญาณ', 'อัศวินมรณะและยมทูตฟื้นเลือดหนึ่งในสามของดาเมจที่ทำได้'],
      ['กระสือถอดหัว', 'กระสือแยกเป็น 2 ร่าง หัวบินไปพ่นไฟได้ทันที ร่างอยู่เฝ้าที่เดิม เดินมาชิดกันแล้วต่อหัวคืนได้ แต่ถ้าร่างถูกทำลาย หัวจะค่อยๆ ตาย'],
      ['มังกรกระดูก', 'บินข้ามป่าเขา พ่นไฟไกล 2 ช่องโดนทั้งกลุ่ม พื้นลุกเป็นไฟวิญญาณ 2 ตา เผาศัตรูที่ยืนอยู่ตาละ 2 เหยื่อที่ตายลุกมาเป็นผีคลานทันที'],
      ['จุดอ่อน: เนื้อตาย', 'พักฟื้นได้เลือดแค่ครึ่งเดียวของเผ่าอื่น'],
    ],
  },
  rachan: {
    name: 'บางระจัน', title: 'เผ่าบางระจัน', color: '#8a5a2b', ground: '#c9b765', tech: 'strategy', special: true, stars: 8,
    desc: 'ชาวบ้านที่ลุกขึ้นสู้ด้วยดาบ ควาย และปืนใหญ่ที่หล่อกันเอง ยิ่งเจ็บยิ่งฮึด ยิ่งอยู่ด้วยกันยิ่งแกร่ง',
    rate: { crop: 1.3, forest: .8 }, cities: ['บางระจัน', 'โพธิ์เก้าต้น', 'บ้านระจัน', 'ทุ่งควาย', 'สี่บัวทอง', 'โพทะเล', 'คอทราย', 'ห้วยไผ่', 'ลานข้าว', 'บ้านขุนโลก'],
    skills: [
      ['ฮึดสู้', 'ทหารที่เลือดเหลือครึ่งหนึ่งหรือน้อยกว่า ตีแรงขึ้น 50%'],
      ['รวมพล', 'เพื่อนที่ยืนติดกันช่วยให้ตีแรงขึ้นตัวละ 10% สูงสุด 30%'],
      ['ค่ายไม้', 'เมืองที่เราตั้งเองมีกำแพงค่ายตั้งแต่ต้น ทหารในเมืองป้องกันแข็งมาก'],
      ['ปืนใหญ่หล่อเอง', 'ยิงไกล 3 ช่องและแรงกว่าเครื่องยิงหิน แต่ลำกล้องร้าว เสียเลือด 2 ทุกครั้งที่ยิง'],
      ['ควายธนู', 'ยักษ์ไม้ไผ่ลงอาคม เดินได้ 2 ช่อง ทุกครั้งที่เดินจะขวิดศัตรูรอบตัว'],
    ],
  },
  jamlaeng: {
    name: 'จำแลง', title: 'เผ่าแปลงร่าง', color: '#c8487e', ground: '#8cc9a4', tech: null, special: true, stars: 5,
    desc: 'ชาวบึงบัวจากตำนานหิมพานต์ ทหารทุกตัวมี 2 ร่าง ร่างคนตั้งรับและยิงไกล ร่างสัตว์เร็วและดุ สลับได้ทุกตา',
    rate: { forest: 1.2, mountain: .7 }, cities: ['บึงบัวทอง', 'วังนาคา', 'สระแก้ว', 'หิมพานต์', 'กินรี', 'ชาละวัน', 'ไกรลาส', 'มักกะลี', 'ธารทิพย์', 'บัวหลวง'],
    skills: [
      ['แปลงร่าง', 'กดสลับร่างได้ตาละครั้ง ไม่เสียการเดินหรือการตี และฟื้นเลือด 1'],
      ['สกิลร่างสัตว์', 'ทุกร่างมีสกิลกดใช้ไม่ซ้ำกัน ใช้แทนการตีแล้วพัก 3 ตา: วานรกระโจนซ้ำ หงส์รักษาเพื่อน กวางนำฝูง เต่าคุ้มภัย จระเข้ม้วนมรณะ งูพ่นม่านพิษ ราชสีห์คำรามสยบ พญานาคเรียกคลื่น'],
      ['ร่างคน', 'ตั้งรับดี นางกินรียิงธนู หมองูเป่ามนตร์ไกล 3 ช่อง เจ้าหญิงนาคร่ายแก้วไกล 2 ช่อง'],
      ['ร่างสัตว์', 'หงส์บินข้ามป่าเขา กวางวิ่ง 3 ช่อง เต่ากระดองแข็งที่สุดในเกม จระเข้งับแล้วฟื้นเลือด ราชสีห์ฆ่าแล้วตีต่อ'],
      ['พิษงู', 'งูจงอางพ่นพิษไกล 2 ช่อง เหยื่อเสียเลือด 1 ทุกตาจนกว่าจะพักฟื้น'],
      ['กลืนไปกับป่า', 'ยืนในป่าได้โบนัสป้องกันตั้งแต่ต้นเกม ไม่ต้องวิจัยธนู'],
      ['จุดอ่อน: ร่างสัตว์เปราะ', 'ร่างที่บุกเก่งจะป้องกันต่ำ ต้องแปลงกลับให้ทัน'],
    ],
  },
  yantra: {
    name: 'เก้ายันต์', title: 'สำนักเก้ายันต์', color: '#16a7a6', ground: '#a9c4b4', tech: null, special: true, stars: 7,
    desc: 'สำนักอาคมกลางหมอก ศิษย์หนุ่มสาวสู้ด้วยยันต์ คำสัตย์ และสิงห์กระดาษ เจ้าสำนักทั้งสองกางอนาเขตของตัวเองได้',
    rate: { fruit: 1.3, animal: 1.2, crop: 1.2 }, cities: ['เก้ายันต์', 'หอระฆัง', 'ม่านหยก', 'กี่ทอง', 'ประตูจันทร์', 'ธารหมึก', 'ผาผนึก', 'สนหมอก', 'ลานสัตย์', 'เงากระดาษ'],
    skills: [
      ['มิติ: ห้วงทอชะตา', 'นางพญาทอชะตาดึงศัตรู 1 ตัวในระยะ 3 ช่องไปดวลกันในอีกมิติ 1 ต่อ 1 ข้างในเวลาหยุด เธอตีฟรี 2 ครั้ง แล้วศัตรูตีกลับ 1 ครั้ง ก่อนเธอปิดท้ายอีก 1 ครั้ง ถ้าศัตรูรอดกลับมาจะขยับไม่ได้ในตาถัดไป ใช้แล้วพัก 5 ตา ดึงคนในเมืองไม่ได้'],
      ['อนาเขต: ลานร้อยระฆัง', 'คุณชายระฆังจันทร์กางลานกว้าง 2 ช่องรอบตัว วาร์ปทุกคนไปลานจันทร์กลางฟ้า ระฆังลั่นทันทีและทุกต้นตา ศัตรูข้างในเจ็บทุกตัว ยิ่งใกล้ยิ่งเจ็บ'],
      ['กติกาลานร้อยระฆัง', 'อยู่ได้ 2 ตา แล้วพัก 5 ตา แตกทันทีถ้าเจ้าของเดิน ตาย หรือเลือดเหลือไม่ถึงครึ่งของตอนกาง ถ้าซ้อนกับอนาเขตศัตรู ฝ่ายที่เลือดน้อยกว่าแตก พลโล่ทุกเผ่าเจ็บครึ่งเดียว'],
      ['หมัดซ้ำรอย', 'นักมวยคาดเชือกตีตัวเดิมซ้ำ แรงขึ้น 50%'],
      ['วางยันต์', 'มือปายันต์วางยันต์บนพื้นข้างตัว ศัตรูที่เดินผ่านเจ็บ 4'],
      ['คำสัตย์', 'มือสัตย์ที่ยังไม่เดินในตานี้ ตีแรงขึ้น 40%'],
      ['หุ่นคุ้มภัย', 'เพื่อนที่ยืนติดหุ่นพยนต์เจ็บน้อยลง 25%'],
      ['จุดอ่อน: ต้องวางแผน', 'ทหารส่วนใหญ่แรงเมื่ออยู่ถูกที่ ถ้าโดนบุกกระจายจะเสียเปรียบ'],
    ],
  },
  phran: {
    name: 'นักล่า', title: 'เผ่านักล่าอสูร', color: '#e6b422', ground: '#8fa866', tech: 'hunting', special: true, stars: 11,
    desc: 'พรานป่าเมเปิลแดงที่ไม่ฆ่าอสูร แต่จับมาเลี้ยงจนโต อสูรป่าจะเดินอยู่บนแผนที่ตั้งแต่ตาแรก ใครจับได้มากกว่า กองทัพยิ่งน่ากลัว',
    rate: { animal: 1.3, forest: 1.15, fruit: 1.2 }, cities: ['เขี้ยวแดง', 'ดงเมเปิล', 'ผาอสูร', 'ถ้ำกระดูก', 'ทุ่งล่า', 'รอยเล็บ', 'หุบคำราม', 'ตะวันดับ', 'โป่งเถื่อน', 'ขลุ่ยลม'],
    skills: [
      ['จับอสูร', 'พรานบ่วงที่อยู่ติดอสูรป่าเลือดเหลือครึ่งเดียวหรือน้อยกว่า กดจับมาเป็นพวกได้ อสูรไม่กินที่ในเมือง เลี้ยงได้ 2 ตัว บวกอีกเมืองละตัว'],
      ['เลี้ยงจนโต', 'ลูกอสูรโตเต็มวัยเมื่ออยู่กับเราครบ 3 ตา หรือชนะ 1 ครั้ง โตแล้วใช้ท่าไม้ตายได้ ใช้แล้วพัก 3 ตา'],
      ['ภูผา: พลิกแผ่นดิน', 'หินพุ่งเป็นแถว 3 ช่อง เจ็บ 5 และกระเด็นออกข้าง หินกลายเป็นกำแพงขวางทาง 2 ตา'],
      ['เมฆา: กลืนแล้วคาย', 'กลืนศัตรู 1 ตัวแล้วคายใส่อีกตัว เจ็บ 5 กับ 4'],
      ['เงา: สามเงา', 'แยกเป็น 3 ร่าง ตัวจริงมีตัวเดียวและเราเท่านั้นที่รู้ ใครตีโดนตัวปลอมเสียแรงฟรี'],
      ['เตาไฟ: ลมหายใจภูเขาไฟ', 'พ่นไฟทะลุแถว 3 ช่อง เจ็บ 5 พื้นเป็นลาวา 2 ตา'],
      ['พฤกษา: ป่าตื่น', 'รากไม้รัดศัตรูในระยะ 2 ช่อง ขยับไม่ได้ในตาถัดไป เพื่อนในวงฟื้นเลือด 4'],
      ['ผู้กลืนตะวัน: กลืนแผ่นดิน', 'อสูรตำนาน มีตัวเดียวในแผนที่ กัดพื้นหายไป 9 ช่องพร้อมศัตรูทุกตัวบนนั้น โดนเผาในท้อง 2 ตา แล้วถูกคายกลับลงมา เว้นเมือง หมู่บ้าน และช่องที่มีเพื่อนเรา'],
      ['รัตติ: หัตถ์ราตรี', 'กรงเล็บยักษ์คว้าศัตรู 2 ตัวในระยะ 3 ช่องมาตบใส่กัน เจ็บตัวละ 6'],
      ['พรานขลุ่ย: เพลงปลุกอสูร', 'เป่าขลุ่ยให้อสูรที่ยืนติดกันเดินและตีได้อีกรอบ'],
      ['เผ่าอื่นก็ล่าได้', 'เผ่าอื่นจับอสูรไม่ได้ แต่ล้มได้ รับ 3 ดาว ตัวตำนานได้ 10 ดาว'],
      ['จุดอ่อน: ช่วงต้นบาง', 'ต้องแบ่งคนไปจับอสูร ถ้าโดนบุกเร็วก่อนอสูรโตจะลำบาก'],
    ],
  },
};
/** how each tribe likes to be played, and how hard it is to learn (1 to 3) */
const PLAY = {kacha: ['บุกไวตั้งแต่ตาแรก',1],hemman: ['คุมภูเขาและแร่ ได้จอมดาบเร็ว',1],saharin: ['โตไวจากไร่และผลไม้',1],hedprai: ['ล่าสัตว์โตไว ซุ่มในป่า',1],takhon: ['ก่อกวนด้วยภูตและหลอกหลอน',3],phidip: ['รบยืดเยื้อ ยิ่งตายยิ่งมาก',2],rachan: ['ตั้งรับในค่าย แล้วสู้เป็นกลุ่ม',2],jamlaeng: ['พลิกแพลงด้วย 2 ร่างและสกิล',3],yantra: ['วางกับดัก แล้วกางอนาเขตปิดเกม',3],phran: ['จับอสูร เลี้ยงให้โต แล้วปล่อยท่าไม้ตาย',2]};
export const TRIBE_IDS = Object.keys(TRIBES); for (const t of TRIBE_IDS) [TRIBES[t].plays, TRIBES[t].hard] = PLAY[t];

// cost, hp, atk, def, mv, range, skills
const U = (name, cost, hp, atk, def, mv, range, skills, tech, desc) => ({ name, cost, hp, atk, def, mv, range, skills: new Set(skills), tech, desc });
export const UNITS = {
  warrior: U('นักรบ', 2, 10, 2, 2, 1, 1, ['dash', 'fortify'], null, 'ทหารพื้นฐาน ราคาถูก'),
  archer: U('พลธนู', 3, 10, 1.5, 1, 1, 2, ['dash', 'fortify'], 'archery', 'ยิงไกล 2 ช่อง'),
  rider: U('ทหารม้า', 3, 10, 2, 1, 2, 1, ['dash', 'escape', 'fortify'], 'riding', 'ตีแล้วเดินหนีได้'),
  defender: U('พลโล่', 3, 15, 1, 2.5, 1, 1, ['fortify'], 'strategy', 'ตัวรับ เลือดและป้องกันสูง แต่สวนกลับเบา'),
  swordsman: U('จอมดาบ', 5, 15, 3, 2.5, 1, 1, ['dash'], 'smithery', 'แกร่งทั้งรุกและรับ'),
  catapult: U('เครื่องยิงหิน', 8, 10, 3, 0, 1, 3, ['stiff'], 'mathematics', 'ยิงไกล 3 ช่อง แต่ป้องกันตัวไม่ได้'),
  knight: U('อัศวิน', 8, 10, 3, 1, 3, 1, ['dash', 'persist', 'fortify'], 'chivalry', 'ฆ่าแล้วตีต่อได้ไม่จำกัด'),
  giant: U('ยักษ์', 10, 40, 4.5, 3.5, 1, 1, ['super'], 'none', 'สุดยอดนักรบ ได้จากการอัปเมือง'),
  spirit: U('ภูตรับใช้', 0, 8, 2, 1, 2, 1, ['dash', 'nocap', 'static'], 'none', 'อยู่ได้ 4 ตาแล้วสลายไป ยึดเมืองไม่ได้'),
  head: U('หัวกระสือ', 4, 8, 2, 1, 2, 2, ['dash', 'fly', 'nocap'], 'none', 'ลอยข้ามป่าเขา พ่นไฟไกล 2 ช่อง ถ้าร่างถูกทำลายจะเสียเลือด 2 ทุกตา'),
  husk: U('ร่างไร้หัว', 4, 8, 1.5, 2, 1, 1, ['dash', 'fortify'], 'none', 'ร่างที่หัวทิ้งไว้ ยังสู้และยึดเมืองได้ อย่าให้ใครทำลาย'),
};
/** second bodies of the shapeshifters; health is shared, so both forms of a pair have the same */
export const TWIN = {}; for (const t of ['warrior', 'archer', 'rider', 'defender', 'swordsman', 'catapult', 'knight', 'giant']) { UNITS['b' + t] = { ...UNITS[t], tech: 'none' }; TWIN[t] = 'b' + t; TWIN['b' + t] = t; }
UNITS.giant2 = { ...UNITS.giant };      // the second master of the Nine Seals school
/** the hunters' beasts: a cub (k...) grows into its adult (g...); the sun eater is born grown, and there is only one */
export const KINDS = ['crag', 'whale', 'cat', 'forge', 'grove'], GROW = {}, LEGEND = 'eclipse', GROW_TURNS = 3, ROCK_TURNS = 2, BURN = 4;
{ const cub = (n, d) => U(n, 3, 10, 1.5, 1.5, 1, 1, ['dash', 'nocap'], 'none', d), C = { crag: ['ลูกภูผา', 'ก้อนหินมีขา โตแล้วแบกภูเขาทั้งลูก'], whale: ['ลูกเมฆา', 'วาฬน้อยลอยบนปุยเมฆ'], cat: ['ลูกเงา', 'เสือดำตัวจิ๋ว หายตัวเก่ง'], forge: ['ลูกเตาไฟ', 'กิ้งก่าน้อย หลังอุ่นเหมือนเตา'], grove: ['ลูกพฤกษา', 'กวางน้อย เขาเพิ่งผลิใบ'] }; for (const k of KINDS) { UNITS['k' + k] = cub(...C[k]); GROW['k' + k] = 'g' + k; } }
Object.assign(UNITS, {
  gcrag: U('ภูผา', 6, 20, 2.5, 3, 1, 1, ['dash', 'nocap'], 'none', 'ภูเขาที่ลุกขึ้นยืน อึดที่สุดในฝูง'), gwhale: U('เมฆา', 6, 15, 2.5, 1.5, 2, 1, ['dash', 'fly', 'nocap'], 'none', 'ครึ่งวาฬครึ่งมังกร ลอยข้ามป่าเขา'),
  gcat: U('เงา', 6, 13, 3, 1, 2, 1, ['dash', 'nocap'], 'none', 'เสือดำหน้ากากกระดูก เร็วและคม'), gforge: U('เตาไฟ', 6, 18, 3, 2, 1, 1, ['dash', 'nocap'], 'none', 'ภูเขาไฟเดินได้ ในท้องเป็นเตาหลอม'),
  ggrove: U('พฤกษา', 6, 15, 2, 2.5, 2, 1, ['dash', 'nocap'], 'none', 'ราชากวางขาว เขาเป็นต้นเมเปิล'), eclipse: U('ผู้กลืนตะวัน', 12, 35, 4, 3, 2, 1, ['super', 'nocap'], 'none', 'อสูรตำนาน ดวงอาทิตย์ที่มันขโมยมายังไหม้อยู่ในซี่โครง'),
});
export const isBeast = t => !!UNITS[t] && (t === LEGEND || KINDS.includes(t.slice(1)) && 'kg'.includes(t[0]));
/** one active skill per beast body; it takes the place of an attack and then rests for three turns */
export const POWERS = {
  bwarrior: { name: 'กระโจน', desc: 'เดินได้อีกครั้งในตานี้', free: true }, barcher: { name: 'ปีกเยียวยา', desc: 'ตัวเองและเพื่อนรอบตัว +4 เลือด หายพิษ' },
  brider: { name: 'นำฝูง', desc: 'เพื่อนรอบตัวที่เดินแล้ว 2 ตัวเดินได้อีก' }, bdefender: { name: 'กระดองคุ้มภัย', desc: 'ตัวเองและเพื่อนรอบตัวป้องกัน +50% ถึงตาหน้า' },
  bswordsman: { name: 'ม้วนมรณะ', desc: 'ศัตรูที่อ่อนสุดข้างตัวเจ็บ 6 และขยับไม่ได้' }, bcatapult: { name: 'ม่านพิษ', desc: 'ศัตรูทุกตัวในระยะ 2 ช่องเจ็บ 1 และโดนพิษ' },
  bknight: { name: 'คำรามสยบ', desc: 'ศัตรูรอบตัวขยับไม่ได้ในตาถัดไป ป้องกันเหลือครึ่ง' }, bgiant: { name: 'คลื่นนาคา', desc: 'ศัตรูทุกตัวในระยะ 2 ช่องเจ็บ 4' },
  yarcher: { name: 'วางยันต์', desc: 'วางกับดักข้างตัว ศัตรูเดินผ่านเจ็บ 4', cool: 2 },
  pgcrag: { name: 'พลิกแผ่นดิน', desc: 'หินพุ่งเป็นแถว 3 ช่อง เจ็บ 5 กระเด็นออกข้าง', pick: 'แตะศัตรูในแนวที่หินจะพุ่งไป' }, pgwhale: { name: 'กลืนแล้วคาย', desc: 'กลืนศัตรูแล้วคายใส่อีกตัว เจ็บ 5 กับ 4', pick: 'แตะศัตรูที่จะกลืน' },
  pgcat: { name: 'สามเงา', desc: 'แยก 3 ร่าง ตีโดนตัวปลอมเสียแรงฟรี', free: true }, pgforge: { name: 'ลมหายใจภูเขาไฟ', desc: 'พ่นไฟทะลุแถว 3 ช่อง เจ็บ 5 ทิ้งลาวา 2 ตา', pick: 'แตะศัตรูในแนวที่จะพ่นไฟ' },
  pggrove: { name: 'ป่าตื่น', desc: 'รากรัดศัตรูในระยะ 2 ช่อง เพื่อนฟื้นเลือด 4' }, peclipse: { name: 'กลืนแผ่นดิน', desc: 'กัดพื้นหายไป 9 ช่องพร้อมศัตรูบนนั้น 2 ตา', pick: 'แตะศัตรูที่เป็นกลางของรอยกัด', cool: 6 },
  pgiant: { name: 'หัตถ์ราตรี', desc: 'คว้าศัตรู 2 ตัวมาตบใส่กัน เจ็บตัวละ 6', pick: 'แตะศัตรูตัวแรกที่จะคว้า' }, pcatapult: { name: 'เพลงปลุกอสูร', desc: 'อสูรที่ยืนติดกันเดินและตีได้อีกรอบ', cool: 2 },
  ygiant: { name: 'ห้วงทอชะตา', desc: 'ดึงศัตรู 1 ตัวไปดวลในอีกมิติ เวลาหยุด ตีฟรี 2 ครั้ง', duel: true, pick: 'แตะศัตรูที่จะดึงไปดวล 1 ต่อ 1', cool: 6 }, ygiant2: { name: 'ลานร้อยระฆัง', desc: 'กางอนาเขตกว้าง 2 ช่อง ศัตรูข้างในเจ็บทุกตา', zone: 2, cool: 6 },
};
/** which active skill this body has, if any */
export const powerId = (type, tribe) => (tribe === 'phran' ? (POWERS['p' + type] ? 'p' + type : null) : tribe === 'yantra' ? (POWERS['y' + type] ? 'y' + type : null) : tribe === 'jamlaeng' && POWERS[type] ? type : null);
export const ZONE_TURNS = 2, SEAL_DMG = 4, PULL = 3, DUEL = 1;      // DUEL scales the Weaver's blows in her own world
export const isGiant = t => t === 'giant' || t === 'bgiant' || t === 'giant2' || t === LEGEND;
/** the krasue and the two halves she comes apart into */
export const SPLIT = 'catapult';
const SPECIAL = {
  takhon: {
    rider: { name: 'เสือสมิง' },
    catapult: { name: 'หมอผี', hp: 10, atk: 2, def: 1, mv: 1, range: 2, skills: new Set(['dash', 'possess', 'fortify']), desc: 'ศัตรูที่ฆ่าได้จะกลายเป็นภูตของเรา' },
    knight: { name: 'ขุนสมิง' },
    giant: { name: 'ตาโขนยักษ์', hp: 30, atk: 4, def: 3, mv: 2, skills: new Set(['super', 'aura']), desc: 'ต้นตาทำดาเมจ 2 ให้ศัตรูรอบตัว' },
  },
  phidip: {
    warrior: { name: 'ผีดิบ', desc: 'ศพเดินได้ กัดแล้วติดเชื้อ' },
    archer: { name: 'พลธนูกระดูก', desc: 'ลูกธนูไฟวิญญาณ ยิงไกล 2 ช่อง' },
    rider: { name: 'ผีหัวขาด', desc: 'ขี่ม้ากระดูก หิ้วหัวตัวเอง ตีแล้วเดินหนีได้' },
    defender: { name: 'ผีดิบเฝ้าโลง', desc: 'ใช้ฝาโลงเป็นโล่ เลือดและป้องกันสูง' },
    swordsman: { name: 'อัศวินมรณะ', skills: new Set(['dash', 'drain']), desc: 'ดาบรูนดูดเลือดศัตรูมาเป็นของตัวเอง' },
    catapult: { name: 'กระสือ', hp: 12, atk: 2.5, def: 1.5, mv: 1, range: 1, skills: new Set(['dash', 'fortify']), desc: 'ถอดหัวได้ แยกเป็นหัวลอยพ่นไฟกับร่างที่เฝ้าอยู่กับพื้น' },
    knight: { name: 'ยมทูต', skills: new Set(['dash', 'persist', 'drain', 'fortify']), desc: 'เกี่ยวแล้วตีต่อได้ไม่จำกัด และดูดเลือดทุกครั้ง' },
    giant: { name: 'มังกรกระดูก', hp: 40, atk: 4, def: 3, mv: 2, range: 2, skills: new Set(['super', 'fly', 'splash', 'soulfire', 'raise']), desc: 'พ่นไฟโดนทั้งกลุ่ม ไฟลุกค้างบนพื้น 2 ตา ใครตายลุกมาเป็นผีคลานทันที' },
    spirit: { name: 'ผีคลาน', hp: 6, atk: 2, def: 1, mv: 1, life: 4, desc: 'ซากศัตรูที่ลุกขึ้นมารับใช้เรา อยู่ได้ 4 ตา ยึดเมืองไม่ได้' },
  },
  rachan: {
    warrior: { name: 'ชาวบ้านดาบ', desc: 'คว้าดาบมาจากบ้าน ใจเกินร้อย' }, archer: { name: 'พรานหน้าไม้', desc: 'ยิงหน้าไม้ไกล 2 ช่อง' },
    rider: { name: 'ชาวนาขี่ควาย', desc: 'ควายคู่ทุ่ง ตีแล้วเดินหนีได้' }, defender: { name: 'โล่ไผ่สาน', desc: 'โล่ไม้ไผ่ทั้งแผ่น เลือดและป้องกันสูง' },
    swordsman: { name: 'หนวดเขี้ยวดาบคู่', desc: 'ยอดดาบสองมือ หนวดโง้งเหมือนเขี้ยว' },
    catapult: { name: 'ปืนใหญ่หล่อเอง', atk: 3.5, skills: new Set(['stiff', 'crack']), desc: 'ยิงไกล 3 ช่อง แรงมาก แต่ลำกล้องร้าว เสียเลือด 2 ทุกครั้งที่ยิง' },
    knight: { name: 'ขุนควายศึก', desc: 'แม่ทัพขี่ควายเกราะไม้ ฆ่าแล้วตีต่อได้ไม่จำกัด' },
    giant: { name: 'ควายธนู', hp: 35, atk: 4, def: 3.5, mv: 2, skills: new Set(['super', 'stampede']), desc: 'ควายไม้ไผ่ลงอาคม ทุกครั้งที่เดินจะขวิดศัตรูรอบตัว' },
  },
  jamlaeng: {
    warrior: { name: 'หนุ่มพลองทอง', cost: 3, desc: 'แปลงเป็นวานรเผือก' }, bwarrior: { name: 'วานรเผือก', cost: 3, atk: 2, def: 1, mv: 2, skills: new Set(['dash']), desc: 'ปราดเปรียว เดินได้ 2 ช่อง' },
    archer: { name: 'นางกินรี', cost: 4, desc: 'ยิงธนูไกล 2 ช่อง แปลงเป็นหงส์ทอง' }, barcher: { name: 'หงส์ทอง', cost: 4, atk: 1.5, def: 1, mv: 3, range: 1, skills: new Set(['dash', 'fly']), desc: 'บินข้ามป่าเขาได้ 3 ช่อง' },
    rider: { name: 'พรานเขากวาง', cost: 4, atk: 2, def: 2, mv: 1, skills: new Set(['dash', 'fortify']), desc: 'ตั้งรับด้วยหอก แปลงเป็นกวางทอง' }, brider: { name: 'กวางทอง', cost: 4, atk: 2, def: 1, mv: 3, skills: new Set(['dash', 'escape']), desc: 'วิ่ง 3 ช่อง ตีแล้วเดินหนีได้' },
    defender: { name: 'ยายเต่า', cost: 4, desc: 'แบกกระดองเป็นโล่ แปลงเป็นเต่ายักษ์' }, bdefender: { name: 'เต่าดอกบัว', cost: 4, atk: 1, def: 3.5, mv: 1, skills: new Set(['fortify']), desc: 'กระดองแข็งที่สุดในเกม' },
    swordsman: { name: 'ชาละวัน', cost: 6, atk: 2.5, desc: 'รูปงามแต่ดุ แปลงเป็นจระเข้' }, bswordsman: { name: 'จระเข้ชาละวัน', cost: 6, atk: 3, def: 1.5, mv: 1, skills: new Set(['dash', 'drain']), desc: 'งับแรงแล้วฟื้นเลือดหนึ่งในสามของดาเมจ' },
    catapult: { name: 'หมองู', cost: 9, atk: 2.5, def: .5, range: 3, skills: new Set(['stiff']), desc: 'เป่าปี่ร่ายมนตร์ไกล 3 ช่อง แปลงเป็นงูจงอาง' }, bcatapult: { name: 'งูจงอาง', cost: 9, atk: 2, def: 1, mv: 1, range: 2, skills: new Set(['dash', 'venom']), desc: 'พ่นพิษไกล 2 ช่อง เหยื่อเสียเลือดทุกตา' },
    knight: { name: 'เจ้าชายสิงห์', cost: 9, atk: 2.5, def: 2, mv: 2, skills: new Set(['dash', 'fortify']), desc: 'ง้าวทองตั้งรับมั่นคง แปลงเป็นราชสีห์' }, bknight: { name: 'ราชสีห์หิมพานต์', cost: 9, atk: 3, def: 1, mv: 3, skills: new Set(['dash', 'persist']), desc: 'ฆ่าแล้วตีต่อได้ไม่จำกัด' },
    giant: { name: 'เจ้าหญิงนาค', hp: 35, atk: 2.5, def: 4, mv: 1, range: 2, skills: new Set(['super']), desc: 'ร่ายแก้วไกล 2 ช่อง แปลงเป็นพญานาค' }, bgiant: { name: 'พญานาค', hp: 35, atk: 4, def: 2.5, mv: 2, range: 1, skills: new Set(['super', 'splash']), desc: 'พุ่งใส่ทั้งกลุ่ม ศัตรูข้างเป้าหมายเจ็บด้วยครึ่งหนึ่ง' },
  },
  yantra: {
    warrior: { name: 'นักมวยคาดเชือก', skills: new Set(['dash', 'fortify', 'combo']), desc: 'ตีตัวเดิมซ้ำ แรงขึ้น 50%' }, archer: { name: 'มือปายันต์', desc: 'ปาไกล 2 ช่อง และวางยันต์ดักบนพื้นได้' },
    rider: { name: 'ผู้ขี่สิงห์กระดาษ', skills: new Set(['dash', 'escape', 'fly', 'fortify']), desc: 'สิงห์พับกระโดดข้ามป่าเขา ตีแล้วเดินหนีได้' }, defender: { name: 'หุ่นพยนต์', skills: new Set(['fortify', 'ward']), desc: 'หุ่นฟางเฝ้าสำนัก เพื่อนที่ยืนติดกันเจ็บน้อยลง 25%' },
    swordsman: { name: 'มือสัตย์', skills: new Set(['dash', 'oath']), desc: 'ถ้ายังไม่เดินในตานี้ ตีแรงขึ้น 40%' }, catapult: { name: 'มือซอสะท้าน', skills: new Set(['stiff', 'push']), desc: 'คลื่นเสียงไกล 3 ช่อง ดันศัตรูถอยไป 1 ช่อง' },
    knight: { name: 'ขุนสิงห์ผนึก', desc: 'สิงห์กระดาษเกราะทองเหลือง ฆ่าแล้วตีต่อได้ไม่จำกัด' },
    giant: { name: 'นางพญาทอชะตา', hp: 35, atk: 3.5, def: 3, mv: 1, range: 2, skills: new Set(['super']), desc: 'ด้ายคมไกล 2 ช่อง ดึงศัตรูไปดวล 1 ต่อ 1 ในอีกมิติได้' },
    giant2: { name: 'คุณชายระฆังจันทร์', hp: 40, atk: 4, def: 3.5, mv: 1, range: 1, skills: new Set(['super']), desc: 'ยกสองนิ้วแล้วระฆังทั้งฟ้าก็ลั่น กางอนาเขตโจมตีทั้งพื้นที่ได้' },
  },
  phran: {
    warrior: { name: 'พรานบ่วง', desc: 'จับอสูรป่าที่เลือดเหลือครึ่งเดียวมาเป็นพวกได้' }, archer: { name: 'พรานธนูเขี้ยว', desc: 'ลูกธนูหัวเขี้ยว ยิงไกล 2 ช่อง' },
    rider: { name: 'ผู้ขี่หมาป่า', desc: 'หมาป่าเทาวิ่งไว ตีแล้วเดินหนีได้' }, defender: { name: 'โล่กระดองอสูร', desc: 'แบกกระดองอสูรทั้งใบ เลือดและป้องกันสูง' },
    swordsman: { name: 'พรานดาบเขา', desc: 'ดาบใหญ่ตัดจากเขาอสูร แกร่งทั้งรุกและรับ' }, catapult: { name: 'พรานขลุ่ย', cost: 6, atk: 1.5, def: 1, mv: 1, range: 2, skills: new Set(['dash', 'fortify']), desc: 'เป่าขลุ่ยปลุกอสูรข้างๆ ให้เดินและตีได้อีกรอบ' },
    knight: { name: 'ขุนเขี้ยวดาบ', desc: 'ขี่เสือเขี้ยวดาบเกราะกระดูก ฆ่าแล้วตีต่อได้ไม่จำกัด' },
    giant: { name: 'รัตติ จ้าวอสูร', hp: 36, atk: 4, def: 3.5, mv: 1, range: 2, skills: new Set(['super']), desc: 'ทายาทผู้กลืนตะวัน กรงเล็บอสูรคู่ลอยตามตัว' },
  },
  kacha: { rider: { name: 'ควาญช้าง' }, knight: { name: 'ขุนช้างศึก' }, giant: { name: 'ยักษ์ทวารบาล' } },
  hemman: { rider: { name: 'ผู้ขี่หมีขาว' }, knight: { name: 'ขุนหมีน้ำแข็ง' }, giant: { name: 'อสูรน้ำแข็ง' } },
  saharin: { rider: { name: 'ผู้ขี่อูฐ' }, knight: { name: 'ฟาโรห์ศึก' }, giant: { name: 'เทพหมาใน' } },
  hedprai: { rider: { name: 'ผู้ขี่กบ' }, knight: { name: 'ขุนกบเกราะไม้' }, giant: { name: 'พฤกษายักษ์' } },
};
const cache = {};
export function unitDef(type, tribe) {
  const k = type + tribe;
  return cache[k] || (cache[k] = { ...UNITS[type], ...((SPECIAL[tribe] || {})[type] || {}) });
}
// a unit on the water rides one of these; health stays its own. Numbers follow the original's naval rework
const B = (name, cost, atk, def, mv, range, skills, tech, desc) => ({ name, cost, atk, def, mv, range, skills: new Set(skills), tech, desc });
export const SHIPS = {
  raft: B('แพ', 0, 0, 2, 2, 1, ['stiff'], null, 'พาทหารข้ามน้ำ สู้ไม่ได้ ต่อเป็นเรือรบได้เมื่ออยู่ในเขตของเรา'),
  scout: B('เรือสอดแนม', 5, 2, 1, 3, 2, ['dash', 'scout'], 'rafting', 'เร็วและมองไกล ยิงธนูไกล 2 ช่อง แต่เปราะ เหมาะล่าเรือปืนใหญ่'),
  rammer: B('เรือกระแทก', 5, 3, 3, 3, 1, ['dash'], 'ramming', 'หัวเรือเหล็กพุ่งชน อึดและแรง เหมาะไล่เรือสอดแนม'),
  bomber: B('เรือปืนใหญ่', 15, 3.5, 2, 2, 3, ['splash', 'stiff'], 'navigation', 'ยิงไกล 3 ช่องโดนรอบเป้าหมาย เดินแล้วยิงไม่ได้ในตาเดียวกัน และสวนกลับไม่ได้'),
  jug: B('เรือยักษ์', 0, 4, 4, 2, 1, ['super', 'smash'], null, 'ยักษ์ลงเรือ ทุกครั้งที่แล่นจะกระแทกศัตรูรอบตัว'),
};
const fleet = {};
export function shipDef(id, type, tribe) {
  const k = id + type + tribe, u = unitDef(type, tribe); return fleet[k] || (fleet[k] = { ...SHIPS[id], cost: u.cost + SHIPS[id].cost, hp: u.hp });
}
export const TRAINABLE = ['warrior', 'archer', 'rider', 'defender', 'swordsman', 'catapult', 'knight'];

export const TECHS = {
  riding: { name: 'ขี่สัตว์', tier: 1, unit: 'rider', does: 'ฝึกทหารม้าได้' },
  roads: { name: 'ถนน', tier: 2, from: 'riding', does: 'สร้างถนน เดินเร็วขึ้น 2 เท่า และเชื่อมเมืองได้ประชากร' },
  trade: { name: 'การค้า', tier: 3, from: 'roads', does: 'สร้างตลาด ได้ดาวเพิ่มทุกตา' },
  faith: { name: 'ศรัทธา', tier: 2, from: 'riding', does: 'สร้างวิหาร และปลดประจำการทหารคืนดาวได้' },
  chivalry: { name: 'อัศวิน', tier: 3, from: 'faith', unit: 'knight', does: 'ฝึกอัศวินได้' },
  organization: { name: 'จัดระเบียบ', tier: 1, does: 'เก็บผลไม้ และมองเห็นพืชไร่' },
  farming: { name: 'กสิกรรม', tier: 2, from: 'organization', does: 'สร้างไร่บนพืช ได้ประชากร 2' },
  construction: { name: 'ก่อสร้าง', tier: 3, from: 'farming', does: 'สร้างกังหันลมข้างไร่ และเผาป่าให้เป็นที่ทำไร่' },
  strategy: { name: 'ยุทธวิธี', tier: 2, from: 'organization', unit: 'defender', does: 'ฝึกพลโล่ได้' },
  medicine: { name: 'โอสถ', tier: 3, from: 'strategy', does: 'ทหารพักฟื้นได้เลือดเพิ่มเป็น 2 เท่า' },
  climbing: { name: 'ปีนเขา', tier: 1, does: 'ขึ้นภูเขาได้ ได้โบนัสป้องกัน และมองเห็นแร่' },
  mining: { name: 'เหมืองแร่', tier: 2, from: 'climbing', does: 'สร้างเหมืองบนแร่ ได้ประชากร 2' },
  smithery: { name: 'ตีเหล็ก', tier: 3, from: 'mining', unit: 'swordsman', does: 'ฝึกจอมดาบ และสร้างโรงตีเหล็ก' },
  meditation: { name: 'สมาธิ', tier: 2, from: 'climbing', does: 'สร้างวิหารบนภูเขา' },
  philosophy: { name: 'ปรัชญา', tier: 3, from: 'meditation', does: 'เทคทุกอย่างถูกลง 33%' },
  hunting: { name: 'ล่าสัตว์', tier: 1, does: 'ล่าสัตว์ป่าได้ประชากร' },
  archery: { name: 'ธนู', tier: 2, from: 'hunting', unit: 'archer', does: 'ฝึกพลธนู และได้โบนัสป้องกันในป่า' },
  spiritualism: { name: 'พงไพร', tier: 3, from: 'archery', does: 'ปลูกป่าใหม่ และสร้างวิหารในป่า' },
  forestry: { name: 'ป่าไม้', tier: 2, from: 'hunting', does: 'สร้างกระท่อมตัดไม้ และถางป่าได้ดาว' },
  mathematics: { name: 'คำนวณ', tier: 3, from: 'forestry', unit: 'catapult', does: 'ฝึกเครื่องยิงหิน และสร้างโรงเลื่อย' },
  fishing: { name: 'ประมง', tier: 1, does: 'จับปลา และสร้างท่าเรือให้ทหารลงแพข้ามน้ำตื้นได้' },
  rafting: { name: 'ใบเรือ', tier: 2, from: 'fishing', ship: 'scout', does: 'ต่อเรือสอดแนม และออกทะเลลึกได้' },
  navigation: { name: 'เดินเรือ', tier: 3, from: 'rafting', ship: 'bomber', does: 'ต่อเรือปืนใหญ่ และทำประมงน้ำลึกได้' },
  ramming: { name: 'เรือเกราะ', tier: 2, from: 'fishing', ship: 'rammer', does: 'ต่อเรือกระแทก หัวเรือเหล็กพุ่งชน' },
};
export const TECH_IDS = Object.keys(TECHS);

// act: what a player can do on a tile inside their territory
export const ACTIONS = {
  fruit: { name: 'เก็บผลไม้', cost: 2, pop: 1, tech: 'organization', res: 'fruit', icon: 'fruit' },
  hunt: { name: 'ล่าสัตว์', cost: 2, pop: 1, tech: 'hunting', res: 'animal', icon: 'animal' },
  fish: { name: 'จับปลา', cost: 2, pop: 1, tech: 'fishing', res: 'fish', icon: 'fish' },
  port: { name: 'ท่าเรือ', cost: 7, pop: 1, tech: 'fishing', on: ['water'], build: 'port' },
  farm: { name: 'ไร่', cost: 5, pop: 2, tech: 'farming', res: 'crop', build: 'farm' },
  mine: { name: 'เหมือง', cost: 5, pop: 2, tech: 'mining', res: 'metal', build: 'mine' },
  lumber: { name: 'กระท่อมตัดไม้', cost: 3, pop: 1, tech: 'forestry', on: ['forest'], build: 'lumber' },
  sawmill: { name: 'โรงเลื่อย', cost: 5, tech: 'mathematics', on: ['field'], build: 'sawmill', near: 'lumber', per: 1 },
  windmill: { name: 'กังหันลม', cost: 5, tech: 'construction', on: ['field'], build: 'windmill', near: 'farm', per: 1 },
  forge: { name: 'โรงตีเหล็ก', cost: 5, tech: 'smithery', on: ['field'], build: 'forge', near: 'mine', per: 2 },
  market: { name: 'ตลาด', cost: 5, tech: 'trade', on: ['field'], build: 'market' },
  temple: { name: 'วิหาร', cost: 20, pop: 1, tech: 'faith', on: ['field'], build: 'temple' },
  ftemple: { name: 'วิหารป่า', cost: 15, pop: 1, tech: 'spiritualism', on: ['forest'], build: 'temple' },
  mtemple: { name: 'วิหารเขา', cost: 20, pop: 1, tech: 'meditation', on: ['mountain'], build: 'temple' },
  road: { name: 'ถนน', cost: 3, tech: 'roads', on: ['field', 'forest'] },
  clear: { name: 'ถางป่า (+1 ดาว)', cost: 0, tech: 'forestry', on: ['forest'] },
  burn: { name: 'เผาป่าทำไร่', cost: 5, tech: 'construction', on: ['forest'] },
  grow: { name: 'ปลูกป่า', cost: 5, tech: 'spiritualism', on: ['field'] },
};

export const REWARDS = {
  2: [['workshop', 'โรงงาน', 'เมืองนี้ได้ +1 ดาวทุกตา'], ['explorer', 'นักสำรวจ', 'เปิดหมอกรอบแผนที่ให้ทันที']],
  3: [['wall', 'กำแพงเมือง', 'ป้องกันเมืองแข็งแกร่ง 4 เท่า'], ['stars', '5 ดาว', 'รับดาวไปใช้ทันที']],
  4: [['growth', 'ประชากร +3', 'เมืองโตเร็วขึ้นทันที'], ['border', 'ขยายเขตแดน', 'อาณาเขตกว้างขึ้นเป็น 2 ช่อง']],
  5: [['park', 'สวนหลวง', '+1 ดาวทุกตา และ +250 แต้ม'], ['giant', 'ยักษ์', 'เรียกสุดยอดนักรบมาประจำเมือง']],
};
// stars per turn on top of what a human capital earns. Hard and crazy follow the original; easy and normal were made gentler
// for the owner, 2026-12-31. slip: how often a bot unit lets a chance to attack go by
/** the gifts a city offers; the Nine Seals school chooses between its two masters */
export const rewardsFor = (level, tribe) => { const r = REWARDS[Math.min(5, level)]; return tribe === 'yantra' && level >= 5 ? [['giant', 'นางพญาทอชะตา', 'ดึงศัตรูไปดวล 1 ต่อ 1 ในมิติที่เวลาหยุด'], ['giant2', 'คุณชายระฆังจันทร์', 'วาร์ปศัตรูทั้งกลุ่ม แล้วโจมตีทั้งพื้นที่ทุกตา'], r[0]] : r; };
export const DIFF = { easy: { name: 'ง่าย', bonus: -2, slip: .45 }, normal: { name: 'ปกติ', bonus: -1, slip: .15 }, hard: { name: 'ยาก', bonus: 1 }, crazy: { name: 'โหด', bonus: 3 } };
export const MAP_SIZE = { 1: 11, 2: 14, 3: 16, 4: 18 };      // by number of opponents
export const SOUL_MAX = 12, SUMMON_COST = 3, HAUNT_COST = 2, SPIRIT_LIFE = 4, FIRE_TURNS = 2, FIRE_DMG = 2;
