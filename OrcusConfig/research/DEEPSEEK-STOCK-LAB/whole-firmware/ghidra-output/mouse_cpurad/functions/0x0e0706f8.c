
void FUN_0e0706f8(byte *param_1,int param_2)

{
  byte *pbVar1;
  char cVar2;
  int iVar3;
  uint uVar4;
  
  param_1[0] = 0;
  param_1[1] = 0;
  param_1[2] = 0;
  param_1[3] = 0;
  param_1[4] = 0;
  pbVar1 = DAT_0e070750;
  param_1[5] = 0;
  param_1[6] = 0;
  param_1[7] = 0;
  if (param_2 << 0x1f < 0) {
    iVar3 = 2;
    *param_1 = *DAT_0e070750;
    uVar4 = 2;
    do {
      if (pbVar1[iVar3] != 0) {
        param_1[uVar4] = pbVar1[iVar3];
        uVar4 = uVar4 + 1 & 0xff;
      }
      iVar3 = iVar3 + 1;
    } while (iVar3 != 8);
  }
  else {
    uVar4 = 2;
  }
  if (param_2 << 0x1e < 0) {
    pbVar1 = DAT_0e070750 + 9;
    *param_1 = *param_1 | DAT_0e070750[8];
    cVar2 = '\x06';
    do {
      pbVar1 = pbVar1 + 1;
      if (*pbVar1 != 0) {
        if (7 < uVar4) {
          return;
        }
        param_1[uVar4] = *pbVar1;
        uVar4 = uVar4 + 1 & 0xff;
      }
      cVar2 = cVar2 + -1;
    } while (cVar2 != '\0');
  }
  return;
}

