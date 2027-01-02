
void FUN_0e084278(int param_1)

{
  char cVar1;
  uint *puVar2;
  int iVar3;
  int extraout_r1;
  int iVar4;
  code *pcVar5;
  code *extraout_r2;
  uint uVar6;
  int iVar7;
  uint uVar8;
  
  FUN_0e085a26(param_1 + 0x18);
  cVar1 = *(char *)(param_1 + 0x10);
  puVar2 = (uint *)(param_1 + -0xb0);
  if (cVar1 == '\x01') {
    iVar3 = 0;
  }
  else {
    iVar3 = -5;
  }
  uVar8 = *puVar2;
  *puVar2 = uVar8 & 0xfffffdff;
  pcVar5 = (code *)0x0;
  if ((uVar8 & 0x200) != 0) {
    iVar7 = param_1 + -0x94;
    iVar4 = iVar3;
    for (uVar6 = 0; (int)uVar6 < (int)(uint)*(byte *)(param_1 + -0x98); uVar6 = uVar6 + 1) {
      if (((int)((*(uint *)(param_1 + -0xac) >> (uVar6 & 0xff)) << 0x1f) < 0) &&
         (pcVar5 = *(code **)(iVar7 + 0x1c), pcVar5 != (code *)0x0)) {
        if (iVar3 < 0) {
          *puVar2 = *puVar2 & ~(1 << (uVar6 & 0xff));
        }
        *(undefined4 *)(iVar7 + 0x1c) = 0;
        (*pcVar5)(iVar7,iVar3);
        iVar4 = extraout_r1;
        pcVar5 = extraout_r2;
      }
      iVar7 = iVar7 + 0x24;
    }
    if ((uVar8 & 0x100) != 0) {
      FUN_0e07dab4(param_1 + -0xa8,iVar4,pcVar5,cVar1);
      return;
    }
  }
  return;
}

