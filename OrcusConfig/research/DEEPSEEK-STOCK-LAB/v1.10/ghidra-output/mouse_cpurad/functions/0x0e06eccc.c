
undefined4 FUN_0e06eccc(int param_1)

{
  undefined2 uVar1;
  int iVar2;
  undefined1 *puVar3;
  undefined1 uVar4;
  uint uVar5;
  int iVar6;
  code *pcVar7;
  longlong lVar8;
  
  iVar2 = DAT_0e06ed48;
  iVar6 = 0;
  do {
    uVar1 = *(undefined2 *)(iVar2 + iVar6 * 2);
    *(char *)(param_1 + iVar6 * 2) = (char)((ushort)uVar1 >> 8);
    *(char *)(param_1 + 1 + iVar6 * 2) = (char)uVar1;
    iVar6 = iVar6 + 1;
  } while (iVar6 != 9);
  thunk_EXT_FUN_2300077c(param_1 + 0x12);
  *(undefined1 *)(param_1 + 0x20) = *DAT_0e06ed4c;
  if ((*(int *)(DAT_0e06ed50 + 4) == 0) ||
     (pcVar7 = *(code **)(*(int *)(DAT_0e06ed50 + 4) + 7), pcVar7 == (code *)0x0)) {
    uVar4 = 0xff;
  }
  else {
    uVar4 = (*pcVar7)();
  }
  puVar3 = DAT_0e06ed54;
  *(undefined1 *)(param_1 + 0x21) = uVar4;
  *(undefined1 *)(param_1 + 0x22) = *puVar3;
  lVar8 = thunk_FUN_0e07e888();
  uVar5 = FUN_0e0682a8((int)(lVar8 * 1000),(int)((ulonglong)(lVar8 * 1000) >> 0x20),0x7a12,0);
  *(char *)(param_1 + 0x24) = (char)(uVar5 / 1000);
  *(char *)(param_1 + 0x23) = (char)(uVar5 / 1000 >> 8);
  return 0x25;
}

