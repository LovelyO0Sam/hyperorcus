
undefined4 FUN_0e06f0b8(undefined4 *param_1,undefined4 param_2,undefined4 param_3)

{
  undefined4 *puVar2;
  undefined4 *puVar1;
  undefined4 uVar3;
  undefined4 extraout_r1;
  undefined4 *puVar4;
  undefined4 *puVar5;
  int iVar6;
  int iVar7;
  
  iVar6 = DAT_0e06f128;
  if (param_1 == (undefined4 *)0x0) {
    return 0;
  }
  iVar7 = 0;
  while (*(char *)(iVar6 + iVar7 * 0x1a) != '\0') {
    iVar7 = iVar7 + 1;
    FUN_0e06e6e0();
    uVar3 = extraout_r1;
    if (iVar7 == 0x1e) goto LAB_0e06f0fa;
  }
  puVar1 = param_1;
  puVar4 = (undefined4 *)(iVar7 * 0x1a + iVar6);
  do {
    puVar2 = puVar1 + 1;
    uVar3 = *puVar1;
    puVar5 = puVar4 + 1;
    *puVar4 = uVar3;
    puVar1 = puVar2;
    puVar4 = puVar5;
  } while (puVar2 != param_1 + 6);
  *(undefined2 *)puVar5 = *(undefined2 *)puVar2;
  iVar6 = iVar7 * 0x1a + iVar6;
  *(undefined4 *)(iVar6 + 0xe) = *(undefined4 *)(iVar6 + 0x12);
  *DAT_0e06f12c = *DAT_0e06f12c + 1;
LAB_0e06f0fa:
  if (*DAT_0e06f12c == 1) {
    FUN_0e07e960(DAT_0e06f130,uVar3,0x20,0,0,0,param_3);
    return 0;
  }
  return 0;
}

