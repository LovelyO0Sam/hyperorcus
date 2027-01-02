
void FUN_0e0c1ba8(int param_1,undefined4 param_2,undefined4 param_3)

{
  undefined4 uVar1;
  uint uVar2;
  undefined8 uVar3;
  
  uVar3 = FUN_0e0b9430(param_2);
  uVar1 = (undefined4)((ulonglong)uVar3 >> 0x20);
  uVar2 = (uint)*(ushort *)(param_1 + ((int)uVar3 + 8) * 2);
  if ((int)(uVar2 << 0x17) < 0) {
    uVar2 = (uVar2 & 0x1fff) >> 9;
    (**(code **)(param_1 + uVar2 * 8))(uVar1,param_3,*(undefined4 *)(param_1 + uVar2 * 8 + 4));
  }
  if (*(code **)(param_1 + 8) == (code *)0x0) {
    return;
  }
                    /* WARNING: Could not recover jumptable at 0x0e0c1be2. Too many branches */
                    /* WARNING: Treating indirect jump as call */
  (**(code **)(param_1 + 8))(uVar1,param_3,*(undefined4 *)(param_1 + 0xc));
  return;
}

