
void FUN_0e079220(int param_1)

{
  char cVar1;
  int iVar2;
  int extraout_r1;
  code *pcVar3;
  code *extraout_r2;
  int iVar4;
  undefined4 extraout_r3;
  uint *puVar5;
  uint uVar6;
  int iVar7;
  uint uVar8;
  
  iVar2 = FUN_0e0843b8();
  puVar5 = (uint *)(param_1 + -8);
  cVar1 = *(char *)(DAT_0e07928c + iVar2 * 4 + 2);
  if (cVar1 != '\x02') {
    uVar8 = *puVar5;
    *puVar5 = uVar8 & 0xfffffbff;
    if ((int)(uVar8 << 0x15) < 0) {
      (**(code **)(*(int *)(DAT_0e079294 + 8) + 0x20))(DAT_0e079294,0);
    }
    FUN_0e0791c4(puVar5,cVar1);
    return;
  }
  *(undefined4 *)(param_1 + 0x60) = DAT_0e079290;
  iVar2 = DAT_0e079294;
  *(undefined4 *)(param_1 + 100) = 3;
  iVar4 = *(int *)(iVar2 + 8);
  *(undefined4 *)(param_1 + 0x68) = 0;
  iVar2 = (**(code **)(iVar4 + 0x1c))(iVar2,0,param_1 + 0x5c);
  if (-1 < iVar2) {
    return;
  }
  uVar8 = *puVar5;
  *puVar5 = uVar8 & 0xfffffdff;
  pcVar3 = (code *)0x0;
  if ((uVar8 & 0x200) != 0) {
    iVar7 = param_1 + 0x14;
    iVar4 = iVar2;
    for (uVar6 = 0; (int)uVar6 < (int)(uint)*(byte *)(param_1 + 0x10); uVar6 = uVar6 + 1) {
      if (((int)((*(uint *)(param_1 + -4) >> (uVar6 & 0xff)) << 0x1f) < 0) &&
         (pcVar3 = *(code **)(iVar7 + 0x1c), pcVar3 != (code *)0x0)) {
        if (iVar2 < 0) {
          *puVar5 = *puVar5 & ~(1 << (uVar6 & 0xff));
        }
        *(undefined4 *)(iVar7 + 0x1c) = 0;
        (*pcVar3)(iVar7,iVar2);
        iVar4 = extraout_r1;
        pcVar3 = extraout_r2;
      }
      iVar7 = iVar7 + 0x24;
    }
    if ((uVar8 & 0x100) != 0) {
      FUN_0e07da7c(param_1,iVar4,pcVar3,extraout_r3);
      return;
    }
  }
  return;
}

