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

fn main(message: u32) -> u32 {
    let state = U32_MAX;
    let state = crc32_one_byte(message[0+:u8], u32:0xEDB88320, state);
    let state = crc32_one_byte(message[8+:u8], u32:0xEDB88320, state);
    let state = crc32_one_byte(message[16+:u8], u32:0xEDB88320, state);
    let state = crc32_one_byte(message[24+:u8], u32:0xEDB88320, state);
    state ^ U32_MAX
}

#[test]
fn against_zlib() {
    assert_eq(main(u32:0), u32:558161692);
    assert_eq(main(u32:1), u32:2583214201);
    assert_eq(main(u32:2), u32:2337085335);
    assert_eq(main(u32:4), u32:2921744459);
    assert_eq(main(u32:8), u32:3840997363);
    assert_eq(main(u32:16), u32:1901955203);
    assert_eq(main(u32:32), u32:2172022818);
    assert_eq(main(u32:64), u32:3125839649);
    assert_eq(main(u32:128), u32:3424479527);
    assert_eq(main(u32:256), u32:545699115);
    assert_eq(main(u32:512), u32:583011186);
    assert_eq(main(u32:1024), u32:642611136);
    assert_eq(main(u32:2048), u32:794267300);
    assert_eq(main(u32:4096), u32:1029864556);
    assert_eq(main(u32:8192), u32:420059644);
    assert_eq(main(u32:16384), u32:1373524700);
    assert_eq(main(u32:32768), u32:3228681372);
    assert_eq(main(u32:65536), u32:945811037);
    assert_eq(main(u32:131072), u32:326286750);
    assert_eq(main(u32:262144), u32:1160256024);
    assert_eq(main(u32:524288), u32:3919402260);
    assert_eq(main(u32:1048576), u32:1803996493);
    assert_eq(main(u32:2097152), u32:3032546238);
    assert_eq(main(u32:4194304), u32:3510472729);
    assert_eq(main(u32:6974419), u32:3459608199);
    assert_eq(main(u32:8388608), u32:449267543);
    assert_eq(main(u32:16777216), u32:1447292810);
    assert_eq(main(u32:33554432), u32:3477782064);
    assert_eq(main(u32:50462976), u32:2344191507);
    assert_eq(main(u32:67108864), u32:640228101);
    assert_eq(main(u32:99393413), u32:2402102967);
    assert_eq(main(u32:100532872), u32:4034440474);
    assert_eq(main(u32:134217728), u32:798971694);
    assert_eq(main(u32:252646906), u32:3310700826);
    assert_eq(main(u32:268435456), u32:1022611320);
    assert_eq(main(u32:299226916), u32:271439208);
    assert_eq(main(u32:326422746), u32:717836029);
    assert_eq(main(u32:536870912), u32:439025620);
    assert_eq(main(u32:582594768), u32:573164672);
    assert_eq(main(u32:650357895), u32:3010655466);
    assert_eq(main(u32:709618477), u32:513656998);
    assert_eq(main(u32:872855470), u32:990841484);
    assert_eq(main(u32:878307045), u32:659017900);
    assert_eq(main(u32:1053147875), u32:4803908);
    assert_eq(main(u32:1073741824), u32:1469619852);
    assert_eq(main(u32:1150368133), u32:3381819864);
    assert_eq(main(u32:1164772427), u32:3166504969);
    assert_eq(main(u32:1323387935), u32:2260681291);
    assert_eq(main(u32:1332631461), u32:790565942);
    assert_eq(main(u32:1365992622), u32:1498087896);
    assert_eq(main(u32:1378476157), u32:3503347918);
    assert_eq(main(u32:1495676479), u32:2021901501);
    assert_eq(main(u32:1517732273), u32:3862719502);
    assert_eq(main(u32:1666783188), u32:786010840);
    assert_eq(main(u32:1669063483), u32:3048890010);
    assert_eq(main(u32:1709912004), u32:1797789792);
    assert_eq(main(u32:1729336863), u32:1654254078);
    assert_eq(main(u32:1951061752), u32:3060578940);
    assert_eq(main(u32:2002585965), u32:648875211);
    assert_eq(main(u32:2064848800), u32:3548289738);
    assert_eq(main(u32:2146652755), u32:1760516957);
    assert_eq(main(u32:2147483648), u32:3439090748);
    assert_eq(main(u32:2180151027), u32:1507738174);
    assert_eq(main(u32:2256980514), u32:3729109735);
    assert_eq(main(u32:2338604060), u32:937682476);
    assert_eq(main(u32:2554028905), u32:4020102818);
    assert_eq(main(u32:2715337982), u32:963337341);
    assert_eq(main(u32:2720162878), u32:3775182742);
    assert_eq(main(u32:2746938327), u32:2091919317);
    assert_eq(main(u32:2751979869), u32:788087746);
    assert_eq(main(u32:2806197605), u32:2395940627);
    assert_eq(main(u32:2810598788), u32:207821741);
    assert_eq(main(u32:2895904043), u32:2797513650);
    assert_eq(main(u32:2949541374), u32:350396994);
    assert_eq(main(u32:2974716903), u32:1193623973);
    assert_eq(main(u32:3054808741), u32:2226882477);
    assert_eq(main(u32:3082367322), u32:3227487395);
    assert_eq(main(u32:3120865559), u32:2078808315);
    assert_eq(main(u32:3157404629), u32:728863840);
    assert_eq(main(u32:3254031380), u32:2560022887);
    assert_eq(main(u32:3380090549), u32:371013532);
    assert_eq(main(u32:3475952095), u32:3555000281);
    assert_eq(main(u32:3516174603), u32:4000130950);
    assert_eq(main(u32:3585780088), u32:2985644521);
    assert_eq(main(u32:3588265342), u32:4189824799);
    assert_eq(main(u32:3636332643), u32:4102688665);
    assert_eq(main(u32:3690799830), u32:2845917051);
    assert_eq(main(u32:3720352504), u32:1319956333);
    assert_eq(main(u32:3727403464), u32:1393524128);
    assert_eq(main(u32:3869315108), u32:3964112608);
    assert_eq(main(u32:3872452464), u32:546597455);
    assert_eq(main(u32:3966859840), u32:2091813955);
    assert_eq(main(u32:4153049871), u32:2028043757);
    assert_eq(main(u32:4200748677), u32:2572278064);
    assert_eq(main(u32:4225131649), u32:3329369267);
    assert_eq(main(u32:4232950427), u32:2080578744);
    assert_eq(main(u32:4240488265), u32:2025343303);
    assert_eq(main(u32:4266611299), u32:1242296830);
    assert_eq(main(u32:4294967295), u32:4294967295);
}
