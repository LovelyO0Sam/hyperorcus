
undefined4 FUN_0e0b62bc(int param_1,undefined4 param_2)

{
  int iVar1;
  int iVar2;
  undefined4 uVar3;
  int extraout_r2;
  byte bVar4;
  int iVar5;
  code *UNRECOVERED_JUMPTABLE;
  undefined4 extraout_r3;
  int iVar6;
  undefined8 uVar7;
  
  bVar4 = *(byte *)(param_1 + 0x28) & 0x1f;
  iVar6 = param_1 + 0x28;
  if (bVar4 == 1) {
    iVar1 = FUN_0e0bf19e(param_1,(char)*(undefined2 *)(param_1 + 0x2c));
LAB_0e0b62ec:
    if (iVar1 != 0) {
      iVar2 = FUN_0e0beb94(iVar6);
      iVar5 = *(int *)(*(int *)(iVar1 + 4) + 8);
      if (iVar2 == 0) {
        UNRECOVERED_JUMPTABLE = *(code **)(iVar5 + 8);
      }
      else {
        UNRECOVERED_JUMPTABLE = *(code **)(iVar5 + 0xc);
      }
      if (UNRECOVERED_JUMPTABLE != (code *)0x0) {
                    /* WARNING: Could not recover jumptable at 0x0e0b630a. Too many branches */
                    /* WARNING: Treating indirect jump as call */
        uVar3 = (*UNRECOVERED_JUMPTABLE)(*(int *)(iVar1 + 4),iVar6,param_2);
        return uVar3;
      }
      goto LAB_0e0b631a;
    }
  }
  else {
    if (bVar4 == 2) {
      iVar1 = FUN_0e0bf1d0(param_1,(char)*(undefined2 *)(param_1 + 0x2c));
      goto LAB_0e0b62ec;
    }
    if ((*(byte *)(param_1 + 0x28) & 0x1f) == 0) {
      iVar1 = FUN_0e0bf216(param_1,*(undefined1 *)(param_1 + 0x29));
      goto LAB_0e0b62ec;
    }
  }
  uVar7 = FUN_0e0be9be(param_1,*(undefined1 *)(param_1 + 0x29));
  if ((int)uVar7 != 0) {
    iVar1 = FUN_0e0beb94(iVar6,(int)((ulonglong)uVar7 >> 0x20),(int)uVar7);
    if (iVar1 == 0) {
      UNRECOVERED_JUMPTABLE = *(code **)(extraout_r2 + 0x10);
    }
    else {
      UNRECOVERED_JUMPTABLE = *(code **)(extraout_r2 + 0xc);
    }
    if (UNRECOVERED_JUMPTABLE != (code *)0x0) {
      (*UNRECOVERED_JUMPTABLE)(param_1,iVar6,param_2);
    }
  }
LAB_0e0b631a:
  iVar6 = FUN_0e0c292c();
  *(undefined4 *)(DAT_0e0b635c + iVar6) = extraout_r3;
  return 0;
}

