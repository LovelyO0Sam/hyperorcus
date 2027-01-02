
undefined4 FUN_0e0b2c1c(int param_1)

{
  undefined2 uVar1;
  undefined1 *puVar2;
  undefined1 uVar3;
  int iVar4;
  uint uVar5;
  int iVar6;
  longlong lVar7;
  
  iVar4 = DAT_0e0b2cac;
  iVar6 = 0;
  do {
    uVar1 = *(undefined2 *)(iVar4 + iVar6 * 2);
    *(char *)(param_1 + iVar6 * 2) = (char)((ushort)uVar1 >> 8);
    *(char *)(param_1 + 1 + iVar6 * 2) = (char)uVar1;
    iVar6 = iVar6 + 1;
  } while (iVar6 != 10);
  iVar4 = thunk_EXT_FUN_23000738();
  puVar2 = DAT_0e0b2cb0;
  *(bool *)(param_1 + 0x14) = iVar4 == 8;
  *(undefined1 *)(param_1 + 0x15) = *puVar2;
  *(char *)(param_1 + 0x16) = (char)*DAT_0e0b2cb4;
  *(undefined1 *)(param_1 + 0x17) = *DAT_0e0b2cb8;
  uVar3 = FUN_0e0b2bc8();
  puVar2 = DAT_0e0b2cbc;
  *(undefined1 *)(param_1 + 0x18) = uVar3;
  *(undefined1 *)(param_1 + 0x19) = *puVar2;
  *(char *)(param_1 + 0x1a) = (char)*DAT_0e0b2cc0;
  *(char *)(param_1 + 0x1b) = (char)*DAT_0e0b2cc4;
  uVar3 = FUN_0e0b2b44(2);
  *(undefined1 *)(param_1 + 0x1c) = uVar3;
  lVar7 = thunk_FUN_0e0bc7e0();
  uVar5 = FUN_0e0b2170((int)(lVar7 * 1000),(int)((ulonglong)(lVar7 * 1000) >> 0x20),0x7a12,0);
  *(char *)(param_1 + 0x1e) = (char)(uVar5 / 1000);
  *(char *)(param_1 + 0x1d) = (char)(uVar5 / 1000 >> 8);
  return 0x1f;
}

