
int FUN_0e074474(void)

{
  byte bVar1;
  int iVar2;
  undefined4 *puVar3;
  int iVar4;
  int iVar5;
  undefined4 uVar6;
  
  iVar4 = thunk_EXT_FUN_23000478();
  iVar5 = DAT_0e074514;
  if (iVar4 != 4) {
    *(undefined4 *)(DAT_0e074514 + 0x10) = DAT_0e074510;
    iVar4 = DAT_0e07451c;
    if (*(char *)(DAT_0e074518 + 0x45) == '\0') {
      uVar6 = DAT_0e07455c;
    }
    else {
      uVar6 = *(undefined4 *)(DAT_0e07451c + 0x10);
    }
    *(undefined4 *)(iVar5 + 0x18) = uVar6;
    iVar2 = DAT_0e074520;
    bVar1 = *(byte *)(DAT_0e074520 + 4);
    *(undefined4 *)(iVar5 + 0x1c) = *(undefined4 *)(iVar4 + 0x10);
    *(undefined1 *)(iVar5 + 9) = *(undefined1 *)((uint)bVar1 * 0xe9 + iVar2 + 0x59);
    *(undefined2 *)(iVar5 + 10) = 0x100;
    *(undefined2 *)(iVar5 + 0xe) = 30000;
    *(undefined1 *)(iVar5 + 0xc) = 1;
    iVar4 = DAT_0e074514;
    *(undefined4 *)(iVar5 + 0x20) = DAT_0e074524;
    uVar6 = DAT_0e074528;
    *(undefined1 *)(iVar5 + 8) = 0;
    *(undefined4 *)(iVar5 + 0x28) = uVar6;
    uVar6 = DAT_0e07452c;
    *(undefined4 *)(iVar5 + 0x24) = 0;
    *(undefined4 *)(iVar5 + 0x2c) = uVar6;
    uVar6 = DAT_0e074530;
    *(undefined4 *)(iVar5 + 0x38) = 0;
    *(undefined4 *)(iVar5 + 0x30) = uVar6;
    *(undefined4 *)(iVar5 + 0x34) = DAT_0e074534;
    *(undefined4 *)(iVar5 + 0x3c) = DAT_0e074538;
    *(undefined4 *)(iVar5 + 0x40) = DAT_0e07453c;
    *(undefined4 *)(iVar5 + 0x44) = DAT_0e074540;
    *(undefined4 *)(iVar5 + 0x48) = DAT_0e074544;
    *(undefined4 *)(iVar5 + 0x4c) = DAT_0e074548;
    *(undefined4 *)(iVar5 + 0x50) = DAT_0e07454c;
    *(undefined4 *)(iVar5 + 0x54) = DAT_0e074550;
    *(undefined4 *)(iVar5 + 0x58) = DAT_0e074554;
    puVar3 = DAT_0e074558;
    *DAT_0e074558 = 0;
    puVar3[1] = 0;
    puVar3[2] = 0;
    iVar5 = thunk_EXT_FUN_2300081c(iVar4);
    iVar4 = 1;
    if (iVar5 != 1) {
      iVar4 = 2;
    }
  }
  return iVar4;
}

