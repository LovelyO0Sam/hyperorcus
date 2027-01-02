
/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */

int FUN_0e078c04(undefined4 param_1,undefined4 param_2)

{
  undefined1 *puVar1;
  int iVar2;
  int iVar3;
  int extraout_r2;
  undefined4 *puVar4;
  uint uVar5;
  
  iVar2 = DAT_0e078c38;
  if (*(char *)(DAT_0e078c38 + 0x3a) != '\0') {
    iVar3 = FUN_0e07b5e4(DAT_0e078c3c,param_2,DAT_0e078c3c);
    puVar4 = _DAT_0e07bd48;
    iVar2 = _DAT_0e07bd44;
    if (iVar3 == 0) {
      puVar1 = (undefined1 *)(_DAT_0e07bd44 + 0x60);
      *(int *)(_DAT_0e07bd44 + 4) = extraout_r2;
      *(undefined1 *)(iVar2 + 0x61) = *puVar1;
      *(undefined1 *)(iVar2 + 0x60) = 7;
      puVar4[0x140] = 1;
      uVar5 = puVar4[0xc1];
      puVar4[0xc0] = 0;
      puVar4[3] = 1;
      if (extraout_r2 == 0) {
        do {
          iVar3 = FUN_0e07b6a8(0x10,0);
        } while (iVar3 == 0);
        puVar4[0x41] = 0;
        puVar4[0x18b] = _DAT_0e07bd50;
        puVar4[0x18c] = 4;
        *puVar4 = 1;
        do {
          iVar3 = FUN_0e07b6a8(1,0);
          puVar4 = _DAT_0e07bd48;
        } while (iVar3 == 0);
        _DAT_0e07bd48[2] = 1;
        do {
          iVar3 = FUN_0e07b6a8(0x20,0);
        } while (iVar3 == 0);
        puVar4[0x41] = 0;
        puVar4[0x42] = 0;
        puVar4[0x140] = 0;
        *(undefined1 *)(iVar2 + 0x60) = *(undefined1 *)(iVar2 + 0x61);
        puVar4[0x47] = 0;
        puVar4[0x46] = 0;
      }
      else {
        uVar5 = uVar5 & 0xffffff3f | 0x33;
      }
      iVar2 = _DAT_0e07bd4c;
      puVar4[0xc0] = uVar5;
    }
    else {
      iVar2 = _DAT_0e07bd54;
    }
    return iVar2;
  }
  iVar3 = FUN_0e07bb14();
  if (iVar3 == DAT_0e078c40) {
    return iVar3;
  }
  *(undefined4 *)(iVar2 + 0x24) = 0xfffffffb;
  iVar2 = FUN_0e0841b4(iVar2 + 0x14);
  return iVar2;
}

