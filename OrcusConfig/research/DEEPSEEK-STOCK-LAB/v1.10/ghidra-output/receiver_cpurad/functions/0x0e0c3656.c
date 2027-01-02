
/* WARNING: Control flow encountered bad instruction data */

void FUN_0e0c3656(undefined4 param_1,uint param_2,undefined4 param_3,undefined1 param_4)

{
  int unaff_r4;
  int iVar1;
  int unaff_r6;
  int unaff_r7;
  undefined8 in_d1;
  undefined8 in_d3;
  
  VectorShiftLeft(in_d3,in_d1,1,1);
  iVar1 = unaff_r4 + param_2 * 2 + (uint)((param_2 >> 3 & 1) != 0);
  DAT_0000005e = param_4;
  *(char *)(unaff_r7 + 0xd) = (char)param_2;
  *(int *)(unaff_r6 + 0x14) = iVar1;
  *(char *)(unaff_r6 + 0xd) = (char)iVar1 * '\x02';
  *(uint *)(iVar1 + 0x44) = param_2 >> 4;
                    /* WARNING: Bad instruction - Truncating control flow here */
  halt_baddata();
}

