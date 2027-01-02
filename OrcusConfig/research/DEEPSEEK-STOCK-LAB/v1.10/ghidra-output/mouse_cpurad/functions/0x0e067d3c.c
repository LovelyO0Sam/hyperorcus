
undefined4 FUN_0e067d3c(void)

{
  char *pcVar1;
  int iVar2;
  int iVar3;
  undefined4 *puVar4;
  undefined1 *puVar5;
  undefined4 uVar6;
  
  pcVar1 = DAT_0e067eb4;
  if (*DAT_0e067eb4 == '\0') {
    uVar6 = 3;
  }
  else {
    (*DAT_0e067eb8)();
    thunk_FUN_0e07deb8(DAT_0e067ebc);
    if (*(code **)(DAT_0e067ec0 + 0x4c) != (code *)0x0) {
      (**(code **)(DAT_0e067ec0 + 0x4c))();
    }
    iVar2 = DAT_0e067ec4;
    *(undefined4 *)(DAT_0e067ec4 + 0x400) = 0;
    *(undefined4 *)(iVar2 + 0x10) = 1;
    iVar3 = DAT_0e067ec8;
    do {
      if (*(int *)(iVar2 + 0x220) != 0) break;
    } while (*(int *)(iVar2 + 0x520) != 0);
    *(undefined4 *)(iVar2 + 0x220) = 0;
    *(undefined4 *)(iVar3 + 0x508) = 0x1f;
    uVar6 = 1;
    *(undefined4 *)(iVar2 + 0x10c) = 0;
    *(undefined4 *)(iVar2 + 0x108) = 0;
    *(undefined4 *)(iVar2 + 0x100) = 0;
    *(undefined4 *)(iVar2 + 0x104) = 0;
    *(undefined4 *)(iVar2 + 0x110) = 0;
    *(undefined4 *)(iVar2 + 0x300) = 0;
    *(undefined4 *)(iVar2 + 0x30c) = 0;
    *(undefined4 *)(iVar2 + 0x314) = 0;
    *(undefined4 *)(iVar2 + 0x318) = 0;
    *(undefined4 *)(iVar2 + 0x31c) = 0;
    *(undefined4 *)(iVar2 + 800) = 0;
    *(undefined4 *)(iVar2 + 0x304) = 0;
    *(undefined4 *)(iVar2 + 0x308) = 0;
    *(undefined4 *)(iVar2 + 0x32c) = 0;
    *(undefined4 *)(iVar2 + 0x330) = 0;
    *(undefined4 *)(iVar2 + 0x490) = 0xffffffff;
    *(undefined4 *)(iVar2 + 0x4b0) = 0xffffffff;
    *(undefined4 *)(iVar2 + 0x20c) = 0;
    *(undefined4 *)(iVar2 + 0x220) = 0;
    *(undefined4 *)(iVar2 + 0x21c) = 0;
    *(undefined4 *)(iVar2 + 0x200) = 0;
    *(undefined4 *)(iVar2 + 0x204) = 0;
    *(undefined4 *)(iVar2 + 0x208) = 0;
    *(undefined4 *)(iVar2 + 0x218) = 0;
    *(undefined4 *)(iVar2 + 0x214) = 0;
    *(undefined4 *)(iVar2 + 0x22c) = 0;
    *(undefined4 *)(iVar2 + 0x230) = 0;
    *(undefined4 *)(iVar3 + 0x61c0) = 0;
    *(undefined4 *)(iVar3 + 0x61c4) = 0;
    *(undefined4 *)(iVar3 + 0x61c8) = 0;
    *(undefined4 *)(iVar3 + 0x61cc) = 0;
    *(undefined4 *)(iVar3 + 0x61d0) = 0;
    *(undefined4 *)(iVar3 + 0x61d4) = 0;
    *(undefined4 *)(iVar3 + 0x61d8) = 0;
    *(undefined4 *)(iVar3 + 0x6308) = 0xffffffff;
    *(undefined4 *)(iVar3 + 0x6200) = 0;
    *(undefined4 *)(iVar2 + 0xa4) = 1;
    *(undefined4 *)(iVar2 + 0x10c) = 0;
    *(undefined4 *)(iVar2 + 0x108) = 0;
    *(undefined4 *)(iVar2 + 0x100) = 0;
    *(undefined4 *)(iVar2 + 0x104) = 0;
    *(undefined4 *)(iVar2 + 0x110) = 0;
    *(undefined4 *)(iVar2 + 0x300) = 0;
    *(undefined4 *)(iVar2 + 0x30c) = 0;
    *(undefined4 *)(iVar2 + 0x318) = 0;
    *(undefined4 *)(iVar2 + 0x31c) = 0;
    *(undefined4 *)(iVar2 + 800) = 0;
    *(undefined4 *)(iVar2 + 0x304) = 0;
    *(undefined4 *)(iVar2 + 0x308) = 0;
    *(undefined4 *)(iVar2 + 0x490) = 0xffffffff;
    *(undefined4 *)(iVar2 + 0x4b0) = 0xffffffff;
    *(undefined4 *)(iVar2 + 0x400) = 0;
    puVar4 = DAT_0e067ecc;
    *pcVar1 = '\0';
    *puVar4 = 0;
    puVar5 = DAT_0e067ed0;
    pcVar1[1] = '\0';
    *puVar5 = 0xb;
    puVar4 = DAT_0e067ed4;
    pcVar1[0x186] = '\0';
    pcVar1[2] = '\0';
    pcVar1[3] = '\0';
    pcVar1[4] = '\0';
    pcVar1[5] = '\0';
    *puVar4 = 0;
    *DAT_0e067ed8 = 0;
    *DAT_0e067edc = 0;
    *DAT_0e067ee0 = 0;
    *DAT_0e067ee4 = 0;
    *DAT_0e067ee8 = 0;
    *DAT_0e067eec = 0;
    *DAT_0e067ef0 = 0;
    *DAT_0e067ef4 = 0;
    *DAT_0e067ef8 = 0;
    *DAT_0e067efc = 0;
    *DAT_0e067f00 = 0;
    *DAT_0e067f04 = 0;
    *DAT_0e067f08 = 0;
  }
  return uVar6;
}

