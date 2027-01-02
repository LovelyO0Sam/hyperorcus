
void FUN_0e0b8e84(undefined1 param_1,undefined4 param_2,undefined4 param_3,undefined4 param_4)

{
  int iVar1;
  int iVar2;
  int iVar3;
  uint uVar4;
  uint uVar5;
  code *pcVar6;
  
  iVar3 = DAT_0e0b8ef8;
  iVar2 = DAT_0e0b8ef4;
  iVar1 = DAT_0e0b8ef0;
  switch(param_1) {
  case 0:
    uVar5 = *(uint *)(DAT_0e0b8eec + 0x30c);
    break;
  case 1:
    uVar5 = *(uint *)(DAT_0e0b8eec + 0x31c);
    break;
  case 2:
    uVar5 = *(uint *)(DAT_0e0b8eec + 0x32c);
    break;
  case 3:
    uVar5 = *(uint *)(DAT_0e0b8eec + 0x33c);
    break;
  default:
    uVar5 = 0;
  }
  uVar4 = 0;
  do {
    if ((int)((uVar5 >> (uVar4 & 0xff)) << 0x1f) < 0) {
      pcVar6 = *(code **)(iVar2 + uVar4 * 4);
      *(undefined4 *)(iVar1 + uVar4 * 4) = 0;
      if (pcVar6 != (code *)0x0) {
        (*pcVar6)(DAT_0e0b8efc,uVar4,*(undefined4 *)(iVar3 + uVar4 * 4),0,param_4);
      }
    }
    uVar4 = uVar4 + 1;
  } while (uVar4 != 0x20);
  return;
}

