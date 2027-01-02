
int FUN_0e07444c(void)

{
  byte bVar1;
  int iVar2;
  undefined4 *puVar3;
  int iVar4;
  int iVar5;
  undefined4 uVar6;
  
  iVar4 = thunk_EXT_FUN_23000478();
  iVar5 = DAT_0e0744ec;
  if (iVar4 != 4) {
    *(undefined4 *)(DAT_0e0744ec + 0x10) = DAT_0e0744e8;
    iVar4 = DAT_0e0744f4;
    if (*(char *)(DAT_0e0744f0 + 0x45) == '\0') {
      uVar6 = DAT_0e074534;
    }
    else {
      uVar6 = *(undefined4 *)(DAT_0e0744f4 + 0x10);
    }
    *(undefined4 *)(iVar5 + 0x18) = uVar6;
    iVar2 = DAT_0e0744f8;
    bVar1 = *(byte *)(DAT_0e0744f8 + 4);
    *(undefined4 *)(iVar5 + 0x1c) = *(undefined4 *)(iVar4 + 0x10);
    *(undefined1 *)(iVar5 + 9) = *(undefined1 *)((uint)bVar1 * 0xe9 + iVar2 + 0x59);
    *(undefined2 *)(iVar5 + 10) = 0x100;
    *(undefined2 *)(iVar5 + 0xe) = 30000;
    *(undefined1 *)(iVar5 + 0xc) = 1;
    iVar4 = DAT_0e0744ec;
    *(undefined4 *)(iVar5 + 0x20) = DAT_0e0744fc;
    uVar6 = DAT_0e074500;
    *(undefined1 *)(iVar5 + 8) = 0;
    *(undefined4 *)(iVar5 + 0x28) = uVar6;
    uVar6 = DAT_0e074504;
    *(undefined4 *)(iVar5 + 0x24) = 0;
    *(undefined4 *)(iVar5 + 0x2c) = uVar6;
    uVar6 = DAT_0e074508;
    *(undefined4 *)(iVar5 + 0x38) = 0;
    *(undefined4 *)(iVar5 + 0x30) = uVar6;
    *(undefined4 *)(iVar5 + 0x34) = DAT_0e07450c;
    *(undefined4 *)(iVar5 + 0x3c) = DAT_0e074510;
    *(undefined4 *)(iVar5 + 0x40) = DAT_0e074514;
    *(undefined4 *)(iVar5 + 0x44) = DAT_0e074518;
    *(undefined4 *)(iVar5 + 0x48) = DAT_0e07451c;
    *(undefined4 *)(iVar5 + 0x4c) = DAT_0e074520;
    *(undefined4 *)(iVar5 + 0x50) = DAT_0e074524;
    *(undefined4 *)(iVar5 + 0x54) = DAT_0e074528;
    *(undefined4 *)(iVar5 + 0x58) = DAT_0e07452c;
    puVar3 = DAT_0e074530;
    *DAT_0e074530 = 0;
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

