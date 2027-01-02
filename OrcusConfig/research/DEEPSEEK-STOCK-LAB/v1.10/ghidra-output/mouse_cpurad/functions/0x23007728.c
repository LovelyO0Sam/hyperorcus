
void FUN_23007728(uint param_1)

{
  code *UNRECOVERED_JUMPTABLE;
  int iVar1;
  byte in_OV;
  
  iVar1 = param_1 << 1;
  UNRECOVERED_JUMPTABLE =
       (code *)cx3(2,0x38,param_1,
                   (uint)(byte)((iVar1 < 0) << 3 | (iVar1 == 0) << 2 |
                                ((param_1 & 0x80000000) != 0) << 1 | in_OV) << 0x1c,param_1,1,0x20);
                    /* WARNING: Could not recover jumptable at 0x23007732. Too many branches */
                    /* WARNING: Treating indirect jump as call */
  (*UNRECOVERED_JUMPTABLE)(UNRECOVERED_JUMPTABLE,iVar1,param_1 << 4);
  return;
}

