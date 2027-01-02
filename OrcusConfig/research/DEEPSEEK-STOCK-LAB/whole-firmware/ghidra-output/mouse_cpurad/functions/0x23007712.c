
void FUN_23007712(int param_1,undefined4 param_2,undefined4 param_3,uint param_4)

{
  uint uVar1;
  code *UNRECOVERED_JUMPTABLE;
  int iVar2;
  byte in_OV;
  undefined1 auVar3 [16];
  undefined1 in_q8 [16];
  undefined1 in_q15 [16];
  
  uVar1 = param_1 << 9;
  auVar3 = VectorSub(in_q8,in_q15,1,1);
  auVar3 = SatQ(auVar3,1,1);
  iVar2 = param_1 << 10;
  UNRECOVERED_JUMPTABLE =
       (code *)cx3(2,0x38,uVar1,
                   (uint)(byte)((iVar2 < 0) << 3 | (iVar2 == 0) << 2 |
                                ((uVar1 & 0x80000000) != 0) << 1 | in_OV) << 0x1c,uVar1,1,0x20);
                    /* WARNING: Could not recover jumptable at 0x23007732. Too many branches */
                    /* WARNING: Treating indirect jump as call */
  (*UNRECOVERED_JUMPTABLE)(auVar3._0_4_,UNRECOVERED_JUMPTABLE,iVar2,param_1 << 0xd,param_4 | uVar1);
  return;
}

