
/* WARNING: Control flow encountered bad instruction data */

void FUN_23008f6e(undefined4 param_1,undefined4 *param_2,undefined4 param_3)

{
  undefined4 unaff_r9;
  undefined4 unaff_r10;
  undefined4 unaff_r11;
  undefined1 in_q3 [16];
  undefined1 in_q4 [16];
  
  *param_2 = param_1;
  param_2[1] = param_2;
  param_2[2] = param_3;
  param_2[3] = unaff_r9;
  param_2[4] = unaff_r10;
  param_2[5] = unaff_r11;
  software_bkpt(0xcd);
  *param_2 = param_1;
  param_2[1] = param_2;
  param_2[2] = param_3;
  param_2[3] = unaff_r9;
  param_2[4] = unaff_r10;
  param_2[5] = unaff_r11;
  VectorMultiply(in_q4,in_q3,1,2,0);
  *param_2 = param_1;
  param_2[1] = param_2;
  param_2[2] = param_3;
  param_2[3] = unaff_r9;
  param_2[4] = unaff_r10;
  param_2[5] = unaff_r11;
                    /* WARNING: Bad instruction - Truncating control flow here */
  halt_baddata();
}

