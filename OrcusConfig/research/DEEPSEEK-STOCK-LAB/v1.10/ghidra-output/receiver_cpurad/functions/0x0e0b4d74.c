
undefined4 FUN_0e0b4d74(int param_1,int *param_2,int param_3)

{
  undefined4 uVar1;
  int iVar2;
  int *piVar3;
  int iVar4;
  int iVar5;
  uint uVar6;
  
  iVar5 = 0;
  iVar4 = *(int *)(param_1 + 0x10);
  do {
    if (*(int *)(iVar4 + 0x78 + iVar5 * 0x10) == param_3) {
      piVar3 = (int *)(iVar4 + iVar5 * 0x10 + 0x80);
      if (*piVar3 != 1) {
        return 0xffffffea;
      }
      *piVar3 = 2;
      goto LAB_0e0b4d9e;
    }
    iVar5 = iVar5 + 1;
  } while (iVar5 != 4);
  uVar6 = *(uint *)(iVar4 + 0xc4);
  *(uint *)(iVar4 + 0xc4) = uVar6 + 1;
  if ((uVar6 & 0xfffc) == 0) {
    iVar5 = (uVar6 & 0xffff) * 0x10;
    iVar2 = iVar5 + iVar4;
    *(int *)(iVar2 + 0x78) = param_3;
    if (*(char *)(iVar4 + 200) != '\0') {
      *(char *)(iVar2 + 0x84) = (char)uVar6;
      *(char *)(iVar4 + (uVar6 & 0xff) + 0xb8) = (char)uVar6;
    }
    *(undefined4 *)(iVar2 + 0x7c) = 1;
    *param_2 = iVar5 + 0x78 + iVar4;
LAB_0e0b4d9e:
    FUN_0e0c22d8(DAT_0e0b4e10,iVar4 + 0x58);
    uVar1 = 0;
  }
  else {
    uVar1 = 0xfffffff4;
  }
  return uVar1;
}

