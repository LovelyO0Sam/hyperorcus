
/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */

int FUN_0e078bdc(undefined4 param_1,undefined4 param_2)

{
  undefined1 *puVar1;
  int iVar2;
  int iVar3;
  int extraout_r2;
  undefined4 *puVar4;
  uint uVar5;
  
  iVar2 = DAT_0e078c10;
  if (*(char *)(DAT_0e078c10 + 0x3a) != '\0') {
    iVar3 = FUN_0e07b5ac(DAT_0e078c14,param_2,DAT_0e078c14);
    puVar4 = _DAT_0e07bd10;
    iVar2 = _DAT_0e07bd0c;
    if (iVar3 == 0) {
      puVar1 = (undefined1 *)(_DAT_0e07bd0c + 0x60);
      *(int *)(_DAT_0e07bd0c + 4) = extraout_r2;
      *(undefined1 *)(iVar2 + 0x61) = *puVar1;
      *(undefined1 *)(iVar2 + 0x60) = 7;
      puVar4[0x140] = 1;
      uVar5 = puVar4[0xc1];
      puVar4[0xc0] = 0;
      puVar4[3] = 1;
      if (extraout_r2 == 0) {
        do {
          iVar3 = FUN_0e07b670(0x10,0);
        } while (iVar3 == 0);
        puVar4[0x41] = 0;
        puVar4[0x18b] = _DAT_0e07bd18;
        puVar4[0x18c] = 4;
        *puVar4 = 1;
        do {
          iVar3 = FUN_0e07b670(1,0);
          puVar4 = _DAT_0e07bd10;
        } while (iVar3 == 0);
        _DAT_0e07bd10[2] = 1;
        do {
          iVar3 = FUN_0e07b670(0x20,0);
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
      iVar2 = _DAT_0e07bd14;
      puVar4[0xc0] = uVar5;
    }
    else {
      iVar2 = _DAT_0e07bd1c;
    }
    return iVar2;
  }
  iVar3 = FUN_0e07badc();
  if (iVar3 == DAT_0e078c18) {
    return iVar3;
  }
  *(undefined4 *)(iVar2 + 0x24) = 0xfffffffb;
  iVar2 = thunk_FUN_0e07d750(iVar2 + 0x14);
  return iVar2;
}

