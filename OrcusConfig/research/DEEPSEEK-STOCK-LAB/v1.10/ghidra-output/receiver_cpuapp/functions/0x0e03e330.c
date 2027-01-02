
void FUN_0e03e330(undefined4 param_1)

{
  int iVar1;
  undefined4 uVar2;
  uint uVar3;
  code *UNRECOVERED_JUMPTABLE;
  undefined8 uVar4;
  
  uVar4 = FUN_0e03e31c();
  iVar1 = DAT_0e03e36c;
  uVar2 = (undefined4)((ulonglong)uVar4 >> 0x20);
  uVar3 = (uint)*(ushort *)(DAT_0e03e36c + ((int)uVar4 + 8) * 2);
  if ((int)(uVar3 << 0x17) < 0) {
    uVar3 = (uVar3 & 0x1fff) >> 9;
    (**(code **)(DAT_0e03e36c + uVar3 * 8))
              (param_1,uVar2,*(undefined4 *)(DAT_0e03e36c + uVar3 * 8 + 4));
  }
  UNRECOVERED_JUMPTABLE = *(code **)(iVar1 + 8);
  if (UNRECOVERED_JUMPTABLE == (code *)0x0) {
    return;
  }
                    /* WARNING: Could not recover jumptable at 0x0e03e366. Too many branches */
                    /* WARNING: Treating indirect jump as call */
  (*UNRECOVERED_JUMPTABLE)(param_1,uVar2,*(undefined4 *)(iVar1 + 0xc));
  return;
}

