# แผ่นดินลอย (Phaendin Loi)

เกมวางแผนผลัดกันเดิน 10 เผ่าบนแผ่นดินลอยเหนือก้อนเมฆ เล่นในเบราว์เซอร์ได้ทั้งคอมและมือถือ ไม่ต้องติดตั้ง

**เล่นเลย: https://boonyakornlert.github.io/phaendin-loi/**

บนมือถือกดแชร์แล้วเลือก "เพิ่มไปยังหน้าจอโฮม" จะได้ไอคอนและเปิดเต็มจอเหมือนแอป

![แผ่นดินลอย](docs/cover.jpg)

- 10 เผ่า ทหาร สัตว์ขี่ เมือง และยักษ์ประจำเผ่าไม่ซ้ำกัน พร้อมเสียงพากย์ไทย
- เผ่าพิเศษ 6 เผ่า: ตาโขน (วิญญาณ) ผีดิบ (หลุมศพ กระสือถอดหัว มังกรกระดูก) บางระจัน (ฮึดสู้ ค่ายไม้ ควายธนู) จำแลง (ทหารทุกตัวแปลงร่างเป็นสัตว์หิมพานต์) เก้ายันต์ (อนาเขตและการดวลในอีกมิติ) และนักล่าอสูร (จับอสูรป่ามาเลี้ยงจนโต แล้วปล่อยท่าไม้ตาย)
- เทคโนโลยี 24 อย่าง เมืองเติบโต ท่าเรือและเรือรบ
- เล่นคนเดียวกับบอท หรือเล่นกับเพื่อนสูงสุด 5 คน

## เล่นกับเพื่อน

1. กด **เล่นกับเพื่อน** แล้ว **สร้างห้องใหม่**
2. ส่งลิงก์หรือรหัส 5 ตัวให้เพื่อน
3. เลือกเผ่า จำนวนบอท และขนาดแมพ แล้วกด **เริ่มเกม**

เบราว์เซอร์ต่อกันโดยตรง (WebRTC) เจ้าของห้องต้องเปิดหน้าเกมไว้ตลอด ใครหลุดให้เปิดลิงก์ห้องเดิมเพื่อกลับมาเล่นต่อ

## For developers

```
cd game
npm install
node build.js            # writes dist/index.html and docs/index.html, one self-contained file
node test/sim.js 10 1    # rule tests
node test/net.js 2 1     # friends' games over a bad line
```

`game/src/engine.js` holds the rules, `ai.js` the bots, `net.js` the friends' games, `view.js` the 3D scene. Models are made by the Python scripts in `blender/`.

## Credits

Inspired by the turn-based strategy genre and The Battle of Polytopia. A fan-made project, not affiliated with Midjiwan AB; all names, models and art here are its own.
Built with [Three.js](https://threejs.org) (MIT), [PeerJS](https://peerjs.com) (MIT) and the [Mitr](https://fonts.google.com/specimen/Mitr) typeface (OFL). The voices are AI-generated with [VoxCPM2](https://huggingface.co/openbmb/VoxCPM2) (Apache-2.0); some artwork was made with Canva and ChatGPT.
