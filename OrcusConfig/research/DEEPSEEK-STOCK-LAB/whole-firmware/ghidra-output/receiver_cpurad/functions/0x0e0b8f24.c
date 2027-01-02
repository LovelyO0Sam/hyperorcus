
undefined4 FUN_0e0b8f24(undefined4 param_1,uint param_2,int param_3)

{
  int iVar1;
  uint uVar2;
  uint *puVar3;
  int iVar4;
  uint uVar5;
  uint *puVar7;
  uint *puVar6;
  
  if (param_2 < 0x20) {
    iVar1 = 0;
    iVar4 = 0;
    uVar2 = 1 << (param_2 & 0xff);
    puVar3 = DAT_0e0b8fe8;
    puVar6 = DAT_0e0b8fe4;
LAB_0e0b8f3e:
    do {
      puVar7 = puVar6 + 1;
      if ((*puVar6 != 0) && ((*puVar6 & uVar2) != 0)) {
        uVar5 = *puVar3;
        if (param_3 == 0) {
          if ((uVar5 & uVar2) == 0) {
            return 0xffffff88;
          }
          *puVar3 = uVar5 & ~uVar2;
          if (iVar1 == 2) {
            *(uint *)(DAT_0e0b8fec + 0x328) = uVar2;
            iVar4 = 1;
            goto LAB_0e0b8f88;
          }
          if (iVar1 == 3) {
            *(uint *)(DAT_0e0b8fec + 0x338) = uVar2;
            return 0;
          }
          if (iVar1 == 1) {
            *(uint *)(DAT_0e0b8fec + 0x318) = uVar2;
            iVar4 = 1;
            goto LAB_0e0b8f7c;
          }
          *(uint *)(DAT_0e0b8fec + 0x308) = uVar2;
          iVar4 = 1;
        }
        else {
          if ((uVar5 & uVar2) != 0) {
            return 0xffffff88;
          }
          *puVar3 = uVar5 | uVar2;
          iVar4 = param_3;
          if (iVar1 == 2) {
            *(uint *)(DAT_0e0b8fec + 0x324) = uVar2;
LAB_0e0b8f88:
            puVar3 = puVar3 + 1;
            iVar1 = 3;
            puVar6 = puVar7;
            goto LAB_0e0b8f3e;
          }
          if (iVar1 == 3) {
            *(uint *)(DAT_0e0b8fec + 0x334) = uVar2;
            return 0;
          }
          if (iVar1 == 1) {
            *(uint *)(DAT_0e0b8fec + 0x314) = uVar2;
LAB_0e0b8f7c:
            puVar3 = puVar3 + 1;
            iVar1 = 2;
            puVar6 = puVar7;
            goto LAB_0e0b8f3e;
          }
          *(uint *)(DAT_0e0b8fec + 0x304) = uVar2;
        }
        puVar3 = puVar3 + 1;
        iVar1 = 1;
        puVar6 = puVar7;
        goto LAB_0e0b8f3e;
      }
      iVar1 = iVar1 + 1;
      puVar3 = puVar3 + 1;
      puVar6 = puVar7;
    } while (iVar1 != 4);
    if (iVar4 != 0) {
      return 0;
    }
  }
  return 0xffffffea;
}

