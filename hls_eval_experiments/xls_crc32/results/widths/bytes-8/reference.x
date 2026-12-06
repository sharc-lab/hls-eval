// Copyright 2020 The XLS Authors
//
// Licensed under the Apache License, Version 2.0 (the "License");
// you may not use this file except in compliance with the License.
// You may obtain a copy of the License at
//
//      http://www.apache.org/licenses/LICENSE-2.0
//
// Unless required by applicable law or agreed to in writing, software
// distributed under the License is distributed on an "AS IS" BASIS,
// WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
// See the License for the specific language governing permissions and
// limitations under the License.

// Performs a table-less crc32 of the input data as in Hacker's Delight:
// https://www.hackersdelight.org/hdcodetxt/crc.c.txt (roughly flavor b)

import std;

const U32_MAX = std::unsigned_max_value<u32:32>();

fn crc32_one_byte(byte: u8, polynomial: u32, crc: u32) -> u32 {
    let crc = crc ^ (byte as u32);
    // 8 rounds of updates.
    for (_, crc): (u32, u32) in u32:0..u32:8 {
        let mask = -(crc & u32:1);
        (crc >> u32:1) ^ (polynomial & mask)
    }(crc)
}

fn main(message: u64) -> u32 {
    let state = U32_MAX;
    let state = crc32_one_byte(message[0+:u8], u32:0xEDB88320, state);
    let state = crc32_one_byte(message[8+:u8], u32:0xEDB88320, state);
    let state = crc32_one_byte(message[16+:u8], u32:0xEDB88320, state);
    let state = crc32_one_byte(message[24+:u8], u32:0xEDB88320, state);
    let state = crc32_one_byte(message[32+:u8], u32:0xEDB88320, state);
    let state = crc32_one_byte(message[40+:u8], u32:0xEDB88320, state);
    let state = crc32_one_byte(message[48+:u8], u32:0xEDB88320, state);
    let state = crc32_one_byte(message[56+:u8], u32:0xEDB88320, state);
    state ^ U32_MAX
}

#[test]
fn against_zlib() {
    assert_eq(main(u64:0), u32:1696784233);
    assert_eq(main(u64:1), u32:2844319735);
    assert_eq(main(u64:2), u32:654825492);
    assert_eq(main(u64:4), u32:3781742995);
    assert_eq(main(u64:8), u32:3066545372);
    assert_eq(main(u64:16), u32:429518402);
    assert_eq(main(u64:32), u32:2622799167);
    assert_eq(main(u64:64), u32:1287593348);
    assert_eq(main(u64:128), u32:907631283);
    assert_eq(main(u64:256), u32:3277182173);
    assert_eq(main(u64:512), u32:4072525376);
    assert_eq(main(u64:1024), u32:2439904122);
    assert_eq(main(u64:2048), u32:1456312590);
    assert_eq(main(u64:4096), u32:50086823);
    assert_eq(main(u64:8192), u32:2862606069);
    assert_eq(main(u64:16384), u32:556378640);
    assert_eq(main(u64:32768), u32:3979621787);
    assert_eq(main(u64:65536), u32:2927496396);
    assert_eq(main(u64:131072), u32:686456418);
    assert_eq(main(u64:262144), u32:4273184127);
    assert_eq(main(u64:524288), u32:2305907972);
    assert_eq(main(u64:1048576), u32:1727323634);
    assert_eq(main(u64:2097152), u32:1653529183);
    assert_eq(main(u64:4194304), u32:1786434821);
    assert_eq(main(u64:8388608), u32:2073217969);
    assert_eq(main(u64:16777216), u32:1480783577);
    assert_eq(main(u64:33554432), u32:534940681);
    assert_eq(main(u64:67108864), u32:2426567081);
    assert_eq(main(u64:134217728), u32:1431475368);
    assert_eq(main(u64:268435456), u32:96618731);
    assert_eq(main(u64:536870912), u32:2766401645);
    assert_eq(main(u64:1073741824), u32:1037141792);
    assert_eq(main(u64:2147483648), u32:3569643515);
    assert_eq(main(u64:4294967296), u32:3718166540);
    assert_eq(main(u64:8589934592), u32:3475707874);
    assert_eq(main(u64:17179869184), u32:3930081342);
    assert_eq(main(u64:34359738368), u32:2694248326);
    assert_eq(main(u64:68719476736), u32:893094134);
    assert_eq(main(u64:137438953472), u32:3306188887);
    assert_eq(main(u64:274877906944), u32:4264986452);
    assert_eq(main(u64:549755813888), u32:2289789266);
    assert_eq(main(u64:1099511627776), u32:1692448094);
    assert_eq(main(u64:2199023255552), u32:1722157831);
    assert_eq(main(u64:4398046511104), u32:1647015861);
    assert_eq(main(u64:8796093022208), u32:1798409937);
    assert_eq(main(u64:17592186044416), u32:2030337049);
    assert_eq(main(u64:35184372088832), u32:1567594889);
    assert_eq(main(u64:70368744177664), u32:364401321);
    assert_eq(main(u64:140737488355328), u32:2216150249);
    assert_eq(main(u64:281474976710656), u32:2084171304);
    assert_eq(main(u64:562949953421312), u32:1460977131);
    assert_eq(main(u64:1125899906842624), u32:21895789);
    assert_eq(main(u64:2251799813685248), u32:2918929761);
    assert_eq(main(u64:4503599627370496), u32:803261752);
    assert_eq(main(u64:9007199254740992), u32:4037475275);
    assert_eq(main(u64:18014398509481984), u32:2505805932);
    assert_eq(main(u64:36028797018963968), u32:1587627810);
    assert_eq(main(u64:72057594037927936), u32:304476159);
    assert_eq(main(u64:144115188075855872), u32:2334965317);
    assert_eq(main(u64:288230376151711744), u32:1649351536);
    assert_eq(main(u64:426891462513309513), u32:2221352386);
    assert_eq(main(u64:431785398466101987), u32:3187116207);
    assert_eq(main(u64:480182190862310274), u32:1615051805);
    assert_eq(main(u64:506097522914230528), u32:2292869279);
    assert_eq(main(u64:576460752303423488), u32:1811502939);
    assert_eq(main(u64:1152921504606846976), u32:2023083789);
    assert_eq(main(u64:1259677342612956269), u32:2222290816);
    assert_eq(main(u64:1401975019450133293), u32:3818194664);
    assert_eq(main(u64:1664082006965628048), u32:3902619887);
    assert_eq(main(u64:2213372793685433669), u32:1264794536);
    assert_eq(main(u64:2305843009213693952), u32:1582104481);
    assert_eq(main(u64:2793939366492605807), u32:3591262708);
    assert_eq(main(u64:3204751797377466275), u32:1383226541);
    assert_eq(main(u64:3622635104365549922), u32:2131105231);
    assert_eq(main(u64:3748885698663016165), u32:2869556648);
    assert_eq(main(u64:4611686018427387904), u32:335453945);
    assert_eq(main(u64:4940793512570295271), u32:3258217420);
    assert_eq(main(u64:5002659484501578772), u32:1104936934);
    assert_eq(main(u64:5081015824350195026), u32:2169541240);
    assert_eq(main(u64:5497668270878603206), u32:1869180689);
    assert_eq(main(u64:5683907904262148363), u32:3832422748);
    assert_eq(main(u64:6012794426471318964), u32:1230516784);
    assert_eq(main(u64:6423881566570745892), u32:1406387358);
    assert_eq(main(u64:6999187069482586282), u32:2729172100);
    assert_eq(main(u64:7168573075015446736), u32:1366317450);
    assert_eq(main(u64:7344016137550452645), u32:3284961142);
    assert_eq(main(u64:7395411327521333562), u32:1525882009);
    assert_eq(main(u64:7924632961377289870), u32:2312048233);
    assert_eq(main(u64:8601041227356247546), u32:1249940049);
    assert_eq(main(u64:8639864973614528307), u32:441573126);
    assert_eq(main(u64:8868458067191819219), u32:1062526819);
    assert_eq(main(u64:9223372036854775808), u32:2291817545);
    assert_eq(main(u64:9468500676243574441), u32:1514552506);
    assert_eq(main(u64:9479178190979456029), u32:1938446790);
    assert_eq(main(u64:9668720222203773837), u32:3201795279);
    assert_eq(main(u64:9693657496857002417), u32:1171114274);
    assert_eq(main(u64:10030140591044633981), u32:819824496);
    assert_eq(main(u64:10044227957358814382), u32:3573244659);
    assert_eq(main(u64:10868428473448699315), u32:4007492866);
    assert_eq(main(u64:11683010602754299640), u32:3815694694);
    assert_eq(main(u64:11798010281309291774), u32:1498395172);
    assert_eq(main(u64:11816273272954031698), u32:3460590748);
    assert_eq(main(u64:11819663538752016979), u32:3992474533);
    assert_eq(main(u64:12052526942484430123), u32:2842334824);
    assert_eq(main(u64:12668183742583713445), u32:2726125269);
    assert_eq(main(u64:13130998430083973451), u32:2505554545);
    assert_eq(main(u64:13404015511768116359), u32:1065786345);
    assert_eq(main(u64:13560949623460796372), u32:3123321361);
    assert_eq(main(u64:13731757008991707580), u32:370653471);
    assert_eq(main(u64:13843823203295766204), u32:4149351304);
    assert_eq(main(u64:14517378368556052826), u32:128704696);
    assert_eq(main(u64:15157957827896759096), u32:3007218361);
    assert_eq(main(u64:15400808211162030953), u32:262285259);
    assert_eq(main(u64:15411482295440406259), u32:2539483362);
    assert_eq(main(u64:15423539271565987247), u32:566784153);
    assert_eq(main(u64:15617929783262992005), u32:2894773874);
    assert_eq(main(u64:15723503782598578176), u32:1828324033);
    assert_eq(main(u64:15851864567310835837), u32:3141719309);
    assert_eq(main(u64:15978792337082307972), u32:2797082219);
    assert_eq(main(u64:16009075980353065439), u32:2466450136);
    assert_eq(main(u64:16694406237478063462), u32:883756323);
    assert_eq(main(u64:17037533284840924289), u32:589561850);
    assert_eq(main(u64:17055641374985550708), u32:2825688354);
    assert_eq(main(u64:17518041094838111210), u32:3388336018);
    assert_eq(main(u64:17837213378474471280), u32:3499431078);
    assert_eq(main(u64:17871743340690854002), u32:3513326900);
    assert_eq(main(u64:18180383651283572255), u32:3216418596);
    assert_eq(main(u64:18193887352020840403), u32:2619069691);
    assert_eq(main(u64:18324955994248304420), u32:38179650);
    assert_eq(main(u64:18349045684624497407), u32:3052410832);
    assert_eq(main(u64:18446744073709551615), u32:558161692);
}
