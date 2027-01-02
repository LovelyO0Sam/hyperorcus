
int FUN_0e0bf2d4(int param_1,int param_2,int param_3,uint param_4,char param_5)

{
  bool bVar1;
  undefined4 uVar2;
  code *pcVar3;
  char *pcVar4;
  int iVar5;
  undefined4 *puVar6;
  uint uVar7;
  
  iVar5 = *(int *)(param_2 + 4);
  uVar7 = param_4;
  uVar2 = FUN_0e0be7f0();
  pcVar3 = *(code **)(*(int *)(iVar5 + 8) + 0x30);
  if ((pcVar3 == (code *)0x0) || (iVar5 = (*pcVar3)(iVar5,uVar2), iVar5 == 0)) {
    iVar5 = -0x16;
  }
  else {
    puVar6 = (undefined4 *)(iVar5 + -4);
    bVar1 = false;
LAB_0e0bf308:
    while( true ) {
      puVar6 = puVar6 + 1;
      pcVar4 = (char *)*puVar6;
      if ((pcVar4 == (char *)0x0) || (*pcVar4 == '\0')) break;
      if (pcVar4[1] != '\x04') goto LAB_0e0bf33c;
      if (bVar1) {
        return 0;
      }
      if (((byte)pcVar4[2] == param_4) && (pcVar4[3] == param_5)) {
        if (pcVar4[4] == '\0') {
          return 0;
        }
        goto LAB_0e0bf338;
      }
    }
    if (bVar1) {
      iVar5 = 0;
    }
    else {
      iVar5 = -0x3d;
    }
  }
  return iVar5;
LAB_0e0bf33c:
  if ((pcVar4[1] != '\x05') || (!bVar1)) goto LAB_0e0bf308;
  if (param_3 == 1) {
    iVar5 = FUN_0e0bf4a4(*(undefined4 *)(param_1 + 0x18),pcVar4,param_2 + 0xc,pcVar4,uVar7);
  }
  else {
    if (param_3 != 2) goto LAB_0e0bf338;
    iVar5 = FUN_0e0bf4dc(*(undefined4 *)(param_1 + 0x18),pcVar4[2],param_2 + 0xc);
  }
  if (iVar5 != 0) {
    return iVar5;
  }
LAB_0e0bf338:
  bVar1 = true;
  goto LAB_0e0bf308;
}

