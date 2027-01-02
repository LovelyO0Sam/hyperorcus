
undefined4 FUN_0e076970(int param_1,undefined4 param_2)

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
    iVar1 = FUN_0e08204c(param_1,(char)*(undefined2 *)(param_1 + 0x2c));
LAB_0e0769a0:
    if (iVar1 != 0) {
      iVar2 = FUN_0e081a42(iVar6);
      iVar5 = *(int *)(*(int *)(iVar1 + 4) + 8);
      if (iVar2 == 0) {
        UNRECOVERED_JUMPTABLE = *(code **)(iVar5 + 8);
      }
      else {
        UNRECOVERED_JUMPTABLE = *(code **)(iVar5 + 0xc);
      }
      if (UNRECOVERED_JUMPTABLE != (code *)0x0) {
                    /* WARNING: Could not recover jumptable at 0x0e0769be. Too many branches */
                    /* WARNING: Treating indirect jump as call */
        uVar3 = (*UNRECOVERED_JUMPTABLE)(*(int *)(iVar1 + 4),iVar6,param_2);
        return uVar3;
      }
      goto LAB_0e0769ce;
    }
  }
  else {
    if (bVar4 == 2) {
      iVar1 = FUN_0e08207e(param_1,(char)*(undefined2 *)(param_1 + 0x2c));
      goto LAB_0e0769a0;
    }
    if ((*(byte *)(param_1 + 0x28) & 0x1f) == 0) {
      iVar1 = FUN_0e0820c4(param_1,*(undefined1 *)(param_1 + 0x29));
      goto LAB_0e0769a0;
    }
  }
  uVar7 = FUN_0e08186c(param_1,*(undefined1 *)(param_1 + 0x29));
  if ((int)uVar7 != 0) {
    iVar1 = FUN_0e081a42(iVar6,(int)((ulonglong)uVar7 >> 0x20),(int)uVar7);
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
LAB_0e0769ce:
  iVar6 = FUN_0e0887ac();
  *(undefined4 *)(DAT_0e076a10 + iVar6) = extraout_r3;
  return 0;
}

