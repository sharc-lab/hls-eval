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

// Implementation of 2D 8x8 inverse discrete cosine transform (IDCT) -- as a
// sequence of 8-point IDCTs -- for rows and columns of the 8x8 "Minimum Coded
// Unit" (MCU) coefficients.
//
// This is a port of the go IDCT algorithm, which is ultimately a fixed-point
// version of Chen et al (1977): https://golang.org/src/image/jpeg/idct.go
//
// Note that this is not likely to be the best algorithm in hardware -- IDCT
// algorithms have a long history of trying to find factorizations that
// minimize the number of multiply operations required -- but it's a canonical
// reference for comparison to other JPEG decoding solutions (e.g. ensuring
// golden reference outputs are identical).


const COEFF_PER_MCU = u32:64;
const COEFF_PER_MCU_U8 = u8:64;
const W1 = s32:2841;    // 2048*sqrt(2)*cos(1*pi/16)
const W2 = s32:2676;    // 2048*sqrt(2)*cos(2*pi/16)
const W3 = s32:2408;    // 2048*sqrt(2)*cos(3*pi/16)
const W5 = s32:1609;    // 2048*sqrt(2)*cos(5*pi/16)
const W6 = s32:1108;    // 2048*sqrt(2)*cos(6*pi/16)
const W7 = s32:565;     // 2048*sqrt(2)*cos(7*pi/16)
const R2 = s32:181;     // 256/sqrt(2)

// Performs an 8-point 1D IDCT.
//
// This uses fixed point scaling factors that are burned in to the computation.
//
// TODO(cdleary): 2020-08-09 It should be possible to parameterize the fixed
// pointness out into types, so that we can consolidate with idct_col below as
// fixed point library comes online.
fn idct_row(s: s32[8]) -> s32[8] {
  let x0 = (s[u8:0] << u32:11) + s32:128;
  let x1 = s[u8:4] << u32:11;
  let x2 = s[u8:6];
  let x3 = s[u8:2];
  let x4 = s[u8:1];
  let x5 = s[u8:7];
  let x6 = s[u8:5];
  let x7 = s[u8:3];

  // Stage 1.
  let x4_old = x4;
  let x5_old = x5;
  let x4 = W1 * x4_old + W7 * x5_old;
  let x5 = W7 * x4_old - W1 * x5_old;
  let x6_old = x6;
  let x7_old = x7;
  let x6 = W5 * x6_old + W3 * x7_old;
  let x7 = W3 * x6_old - W5 * x7_old;

  // Stage 2.
  let x8 = x0 + x1;
  let x0 = x0 - x1;
  let x2_old = x2;
  let x3_old = x3;
  let x2 = W6 * x3_old - W2 * x2_old;
  let x3 = W2 * x3_old + W6 * x2_old;
  let xr4 = R2 * x4;
  let xr5 = R2 * x5;
  let xr6 = R2 * x6;
  let xr7 = R2 * x7;
  let x1 = x4 + x6;
  let x6 = x5 + x7;

  // Stage 3.
  let x7 = x8 + x3;
  let x8 = x8 - x3;
  let x3 = x0 + x2;
  let x0 = x0 - x2;
  let x2 = ((xr4 - xr6) + (xr5 - xr7) + s32:128) >> u32:8;
  let x4 = ((xr4 - xr6) - (xr5 - xr7) + s32:128) >> u32:8;

  // Stage 4.
  let result = s32[8]:[
    (x7 + x1) >> u32:8,
    (x3 + x2) >> u32:8,
    (x0 + x4) >> u32:8,
    (x8 + x6) >> u32:8,
    (x8 - x6) >> u32:8,
    (x0 - x4) >> u32:8,
    (x3 - x2) >> u32:8,
    (x7 - x1) >> u32:8,
  ];
  result
}



// Extracts a row (8 adjacent values) from a 64-value coefficient array.
fn get_row(a: s32[COEFF_PER_MCU], rowno: u8) -> s32[8] {
  s32[8]:[
    a[u8:8 * rowno + u8:0],
    a[u8:8 * rowno + u8:1],
    a[u8:8 * rowno + u8:2],
    a[u8:8 * rowno + u8:3],
    a[u8:8 * rowno + u8:4],
    a[u8:8 * rowno + u8:5],
    a[u8:8 * rowno + u8:6],
    a[u8:8 * rowno + u8:7],
  ]
}

// Runs a row-wise IDCT over each of the 8-element rows of f.
fn idct_rows(f: s32[COEFF_PER_MCU]) -> s32[COEFF_PER_MCU] {
  let row0 = idct_row(get_row(f, u8:0));
  let row1 = idct_row(get_row(f, u8:1));
  let row2 = idct_row(get_row(f, u8:2));
  let row3 = idct_row(get_row(f, u8:3));
  let row4 = idct_row(get_row(f, u8:4));
  let row5 = idct_row(get_row(f, u8:5));
  let row6 = idct_row(get_row(f, u8:6));
  let row7 = idct_row(get_row(f, u8:7));
  row0 ++ row1 ++ row2 ++ row3 ++ row4 ++ row5 ++ row6 ++ row7
}

// Performs an 8-point 1D IDCT.
//
// This is nearly identical to the above, but uses slightly different fixed
// point.
//
// TODO(cdleary): 2020-08-09 It should be possible to parameterize the fixed
// pointness out into types, so that we can consolidate with idct_row as fixed
// point library comes online.
fn idct_col(s: s32[8]) -> s32[8] {

  // Prescale.
  let y0 = (s[u8:0] << u32:8) + s32:8192;
  let y1 = s[u8:4] << u32:8;
  let y2 = s[u8:6];
  let y3 = s[u8:2];
  let y4 = s[u8:1];
  let y5 = s[u8:7];
  let y6 = s[u8:5];
  let y7 = s[u8:3];

  // Stage 1.
  let y4_old = y4;
  let y5_old = y5;
  let y4 = (W1 * y4_old + W7 * y5_old + s32:4) >> u32:3;
  let y5 = (W7 * y4_old - W1 * y5_old + s32:4) >> u32:3;
  let y6_old = y6;
  let y7_old = y7;
  let y6 = (W5 * y6_old + W3 * y7_old + s32:4) >> u32:3;
  let y7 = (W3 * y6_old - W5 * y7_old + s32:4) >> u32:3;

  // Stage 2.
  let y8 = y0 + y1;
  let y0 = y0 - y1;
  let y2_old = y2;
  let y3_old = y3;
  let y2 = (W6 * y3_old - W2 * y2_old + s32:4) >> u32:3;
  let y3 = (W2 * y3_old + W6 * y2_old + s32:4) >> u32:3;
  let yr4 = R2 * y4;
  let yr5 = R2 * y5;
  let yr6 = R2 * y6;
  let yr7 = R2 * y7;
  let y1 = y4 + y6;
  let y6 = y5 + y7;

  // Stage 3.
  let y7 = y8 + y3;
  let y8 = y8 - y3;
  let y3 = y0 + y2;
  let y0 = y0 - y2;
  let y2 = ((yr4 - yr6) + (yr5 - yr7) + s32:128) >> u32:8;
  let y4 = ((yr4 - yr6) - (yr5 - yr7) + s32:128) >> u32:8;

  // Stage 4.
  s32[8]:[
    (y7 + y1) >> u32:14,
    (y3 + y2) >> u32:14,
    (y0 + y4) >> u32:14,
    (y8 + y6) >> u32:14,
    (y8 - y6) >> u32:14,
    (y0 - y4) >> u32:14,
    (y3 - y2) >> u32:14,
    (y7 - y1) >> u32:14,
  ]
}

// Extracts a column (8 strided values) from a 64-value coefficient array.
fn get_col(a: s32[COEFF_PER_MCU], colno: u8) -> s32[8] {
  s32[8]:[
    a[u8:8 * u8:0 + colno],
    a[u8:8 * u8:1 + colno],
    a[u8:8 * u8:2 + colno],
    a[u8:8 * u8:3 + colno],
    a[u8:8 * u8:4 + colno],
    a[u8:8 * u8:5 + colno],
    a[u8:8 * u8:6 + colno],
    a[u8:8 * u8:7 + colno],
  ]
}

// Runs a column-wise IDCT over each of the 8-element columns of f.
fn idct_cols(f: s32[COEFF_PER_MCU]) -> s32[COEFF_PER_MCU] {
  let col0 = idct_col(get_col(f, u8:0));
  let col1 = idct_col(get_col(f, u8:1));
  let col2 = idct_col(get_col(f, u8:2));
  let col3 = idct_col(get_col(f, u8:3));
  let col4 = idct_col(get_col(f, u8:4));
  let col5 = idct_col(get_col(f, u8:5));
  let col6 = idct_col(get_col(f, u8:6));
  let col7 = idct_col(get_col(f, u8:7));
  // Concatenate the columns. This is awkward to do today...
  // TODO(leary): 2020-08-03 Come up with a plan for making this better.
  for (i, accum): (u8, s32[COEFF_PER_MCU]) in u8:0..COEFF_PER_MCU_U8 {
    let val: s32 = match i & u8:7 {
      u8:0 => col0[i >> u8:3],
      u8:1 => col1[i >> u8:3],
      u8:2 => col2[i >> u8:3],
      u8:3 => col3[i >> u8:3],
      u8:4 => col4[i >> u8:3],
      u8:5 => col5[i >> u8:3],
      u8:6 => col6[i >> u8:3],
      u8:7 => col7[i >> u8:3],
      _ => fail!("invalid_column_index", s32:0)
    };
    update(accum, i, val)
  }(s32[COEFF_PER_MCU]:[0, ...])
}

pub fn idct(f: s32[COEFF_PER_MCU]) -> s32[COEFF_PER_MCU] {
  let f = idct_rows(f);
  let f = idct_cols(f);
  f
}

// Test case that has row0 populated with some values.


// Test case that has row0 and (1, 1) populated with some values.


// Test case that has row0 and col0 populated with some values.


// Test case that is quite "busy" in the input space, even the highest
// frequency value is non-zero.
