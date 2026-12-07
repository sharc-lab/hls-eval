// Copyright 2022 The XLS Authors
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
fn gfmul2(input: u8) -> u8 {
    let result = input << 1;
    if input & u8:0x80 != u8:0 { result ^ u8:0x1b } else { result }
}
fn gfmul3(input: u8) -> u8 {
    let result = gfmul2(input);
    result ^ input
}
fn mix_column(col: u8[4]) -> u8[4]{
    u8[4]:[
        gfmul2(col[0]) ^ gfmul3(col[1]) ^ col[2] ^ col[3],
        col[0] ^ gfmul2(col[1]) ^ gfmul3(col[2]) ^ col[3],
        col[0] ^ col[1] ^ gfmul2(col[2]) ^ gfmul3(col[3]),
        gfmul3(col[0]) ^ col[1] ^ col[2] ^ gfmul2(col[3]),
    ]
}
fn main(message: u32) -> u32 {
    let col = mix_column(u8[4]:[message[24+:u8], message[16+:u8],
                               message[8+:u8], message[0+:u8]]);
    col[0] ++ col[1] ++ col[2] ++ col[3]
}
#[test]
fn reference_vectors() {
    assert_eq(main(u32:0), u32:0);
    assert_eq(main(u32:4294967295), u32:4294967295);
    assert_eq(main(u32:3675476805), u32:2387452348);
    assert_eq(main(u32:2387452348), u32:3444589830);
    assert_eq(main(u32:1), u32:16843522);
    assert_eq(main(u32:2), u32:33687044);
    assert_eq(main(u32:4), u32:67374088);
    assert_eq(main(u32:8), u32:134748176);
    assert_eq(main(u32:16), u32:269496352);
    assert_eq(main(u32:32), u32:538992704);
    assert_eq(main(u32:64), u32:1077985408);
    assert_eq(main(u32:128), u32:2155911963);
    assert_eq(main(u32:256), u32:16974337);
    assert_eq(main(u32:512), u32:33948674);
    assert_eq(main(u32:1024), u32:67897348);
    assert_eq(main(u32:2048), u32:135794696);
    assert_eq(main(u32:4096), u32:271589392);
    assert_eq(main(u32:8192), u32:543178784);
    assert_eq(main(u32:16384), u32:1086357568);
    assert_eq(main(u32:32768), u32:2157648768);
    assert_eq(main(u32:65536), u32:50462977);
    assert_eq(main(u32:131072), u32:100925954);
    assert_eq(main(u32:262144), u32:201851908);
    assert_eq(main(u32:524288), u32:403703816);
    assert_eq(main(u32:1048576), u32:807407632);
    assert_eq(main(u32:2097152), u32:1614815264);
    assert_eq(main(u32:4194304), u32:3229630528);
    assert_eq(main(u32:8388608), u32:2602270848);
    assert_eq(main(u32:16777216), u32:33620227);
    assert_eq(main(u32:33554432), u32:67240454);
    assert_eq(main(u32:67108864), u32:134480908);
    assert_eq(main(u32:134217728), u32:268961816);
    assert_eq(main(u32:268435456), u32:537923632);
    assert_eq(main(u32:536870912), u32:1075847264);
    assert_eq(main(u32:1073741824), u32:2151694528);
    assert_eq(main(u32:2147483648), u32:461406363);
    assert_eq(main(u32:4106073386), u32:2960868955);
    assert_eq(main(u32:665742111), u32:3552738962);
    assert_eq(main(u32:3385795573), u32:366756957);
    assert_eq(main(u32:438547015), u32:2765524785);
    assert_eq(main(u32:4000215180), u32:2301554484);
    assert_eq(main(u32:3011232584), u32:2069073382);
    assert_eq(main(u32:620952010), u32:2147191579);
    assert_eq(main(u32:613522061), u32:4146402918);
    assert_eq(main(u32:2776442533), u32:1435525374);
    assert_eq(main(u32:1411999241), u32:3164973729);
    assert_eq(main(u32:1333861420), u32:912163348);
    assert_eq(main(u32:1285907671), u32:3748021152);
    assert_eq(main(u32:360059802), u32:961998965);
    assert_eq(main(u32:106834146), u32:606090659);
    assert_eq(main(u32:349332607), u32:1584959348);
    assert_eq(main(u32:2608043652), u32:2857912384);
    assert_eq(main(u32:2544867345), u32:1450188983);
    assert_eq(main(u32:3467713424), u32:3289047768);
    assert_eq(main(u32:1369530592), u32:3662154729);
    assert_eq(main(u32:4189332692), u32:3727843891);
    assert_eq(main(u32:2755230314), u32:137549664);
    assert_eq(main(u32:4251631934), u32:2689551563);
    assert_eq(main(u32:633818144), u32:1950620324);
    assert_eq(main(u32:2306562715), u32:1158344844);
    assert_eq(main(u32:2305368195), u32:297287380);
    assert_eq(main(u32:3763831452), u32:1011816397);
    assert_eq(main(u32:2729235539), u32:936724515);
    assert_eq(main(u32:973348639), u32:2014060907);
    assert_eq(main(u32:48932655), u32:2836450325);
    assert_eq(main(u32:2860078792), u32:1516911681);
    assert_eq(main(u32:859265986), u32:2792550310);
    assert_eq(main(u32:1738549147), u32:2311995139);
    assert_eq(main(u32:1872863644), u32:458369170);
    assert_eq(main(u32:541835044), u32:105407196);
    assert_eq(main(u32:902938443), u32:4129119399);
    assert_eq(main(u32:876371868), u32:4012968220);
    assert_eq(main(u32:1024507992), u32:3525205543);
    assert_eq(main(u32:1619558812), u32:1584352906);
    assert_eq(main(u32:3712382137), u32:2792661799);
    assert_eq(main(u32:2551555674), u32:3893966004);
    assert_eq(main(u32:2756621848), u32:803321151);
    assert_eq(main(u32:2632294776), u32:3469584395);
    assert_eq(main(u32:3443143007), u32:2713023737);
    assert_eq(main(u32:2039549143), u32:2172883619);
    assert_eq(main(u32:2783481895), u32:3319930818);
    assert_eq(main(u32:4222442277), u32:2138214314);
    assert_eq(main(u32:2094007884), u32:3649139914);
    assert_eq(main(u32:1140243579), u32:1074813817);
    assert_eq(main(u32:1723003964), u32:3374474132);
    assert_eq(main(u32:548781853), u32:647419728);
    assert_eq(main(u32:4237580912), u32:1850821681);
    assert_eq(main(u32:3507120269), u32:1123059467);
    assert_eq(main(u32:2739816896), u32:103031906);
    assert_eq(main(u32:3425416470), u32:1565043965);
    assert_eq(main(u32:3103315425), u32:1289144615);
    assert_eq(main(u32:4189253769), u32:1560555611);
    assert_eq(main(u32:1200550773), u32:2168171358);
    assert_eq(main(u32:2670608084), u32:3176507929);
    assert_eq(main(u32:1250007538), u32:1729228601);
    assert_eq(main(u32:2785937364), u32:2523382091);
    assert_eq(main(u32:1081290447), u32:4095419672);
    assert_eq(main(u32:2810448485), u32:2916063414);
    assert_eq(main(u32:232551720), u32:941179886);
    assert_eq(main(u32:2822424440), u32:3136720878);
    assert_eq(main(u32:3586762131), u32:3342590773);
    assert_eq(main(u32:2723348352), u32:3600584267);
    assert_eq(main(u32:404285511), u32:3075211862);
    assert_eq(main(u32:3997245780), u32:1901793761);
    assert_eq(main(u32:3412832392), u32:140400790);
    assert_eq(main(u32:2660333778), u32:637375215);
    assert_eq(main(u32:4088045916), u32:3843613885);
    assert_eq(main(u32:462158183), u32:778162321);
    assert_eq(main(u32:2464949660), u32:2846001991);
    assert_eq(main(u32:726494590), u32:2457353889);
    assert_eq(main(u32:433705599), u32:4020436702);
    assert_eq(main(u32:122059724), u32:1942681783);
    assert_eq(main(u32:944302056), u32:2809300524);
    assert_eq(main(u32:1552802484), u32:1658112504);
    assert_eq(main(u32:524819262), u32:3281789710);
    assert_eq(main(u32:2855317983), u32:1910348225);
    assert_eq(main(u32:2211458626), u32:436783588);
    assert_eq(main(u32:3029730105), u32:3904859936);
    assert_eq(main(u32:50391872), u32:2909081198);
    assert_eq(main(u32:3719326945), u32:3891498361);
    assert_eq(main(u32:3178514397), u32:1732328270);
    assert_eq(main(u32:1625333514), u32:1846262731);
    assert_eq(main(u32:2890738453), u32:2858322083);
    assert_eq(main(u32:3627618354), u32:3265828670);
    assert_eq(main(u32:3496825869), u32:1442513480);
    assert_eq(main(u32:4050562680), u32:2646364216);
    assert_eq(main(u32:2740179393), u32:3098284517);
    assert_eq(main(u32:1684361024), u32:1748983558);
    assert_eq(main(u32:2819035498), u32:973026081);
    assert_eq(main(u32:271245753), u32:113587090);
    assert_eq(main(u32:692281646), u32:3626162693);
    assert_eq(main(u32:3706552161), u32:2449304623);
    assert_eq(main(u32:354273458), u32:2011057813);
    assert_eq(main(u32:3716008621), u32:1104135050);
    assert_eq(main(u32:3261745342), u32:3614499096);
    assert_eq(main(u32:3642207390), u32:2726704364);
    assert_eq(main(u32:3518955563), u32:1218384769);
    assert_eq(main(u32:2198552331), u32:887090108);
    assert_eq(main(u32:3012773752), u32:3963561706);
    assert_eq(main(u32:2857090350), u32:30339663);
    assert_eq(main(u32:3372049614), u32:1028371549);
    assert_eq(main(u32:2141145332), u32:4168513445);
    assert_eq(main(u32:2868213954), u32:4044485367);
    assert_eq(main(u32:2782763171), u32:370453996);
    assert_eq(main(u32:2790808189), u32:2558905609);
    assert_eq(main(u32:773083449), u32:147641157);
    assert_eq(main(u32:11244417), u32:4100066849);
    assert_eq(main(u32:1377291645), u32:760038358);
    assert_eq(main(u32:2111636331), u32:4004649871);
    assert_eq(main(u32:1388020442), u32:712541024);
    assert_eq(main(u32:1641954880), u32:3317957571);
    assert_eq(main(u32:3696351704), u32:1373001564);
    assert_eq(main(u32:3558894337), u32:3106414894);
    assert_eq(main(u32:2681541409), u32:1933184830);
    assert_eq(main(u32:641033703), u32:2433018863);
    assert_eq(main(u32:382036726), u32:3838772834);
    assert_eq(main(u32:3981446008), u32:1109926791);
    assert_eq(main(u32:3672731437), u32:3448740521);
    assert_eq(main(u32:246479435), u32:1714130126);
    assert_eq(main(u32:2496103748), u32:2698088045);
    assert_eq(main(u32:1099126142), u32:937290473);
    assert_eq(main(u32:2511734198), u32:1130096736);
    assert_eq(main(u32:2379593382), u32:1968955064);
    assert_eq(main(u32:3719886116), u32:2744580217);
}
