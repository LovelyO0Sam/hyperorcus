
void FUN_0e06a928(void)

{
  int iVar1;
  int iVar2;
  byte *pbVar3;
  int iVar4;
  
  iVar1 = FUN_0e0802e6(DAT_0e06a9e0);
  if (iVar1 == 1) {
    FUN_0e080306(DAT_0e06a9e4,0);
    FUN_0e06a8bc();
    iVar2 = 0;
    iVar1 = *DAT_0e06a9e8;
    iVar4 = *DAT_0e06a9ec;
    pbVar3 = DAT_0e06a9f0;
    do {
      if ((*pbVar3 != 0) && (1 < *pbVar3 - 0x10)) {
        if ((iVar1 == 0) || (pbVar3[6] != *(byte *)(iVar1 + 6))) {
          if ((iVar4 != 0) && (pbVar3[6] == *(byte *)(iVar4 + 6))) {
            *pbVar3 = 0;
          }
        }
        else {
          *pbVar3 = 0;
        }
      }
      iVar2 = iVar2 + 1;
      pbVar3 = pbVar3 + 7;
    } while (iVar2 != 0xb);
  }
  else {
    iVar1 = FUN_0e0802e6(DAT_0e06a9e0);
    if (iVar1 == 2) {
      *DAT_0e06a9f4 = 0;
      FUN_0e06a558(1);
      *DAT_0e06a9f8 = 0;
      FUN_0e069bec();
      iVar1 = *DAT_0e06a9fc;
      iVar4 = *DAT_0e06aa00;
      iVar2 = 0;
      pbVar3 = DAT_0e06a9f0;
      do {
        if ((*pbVar3 != 0) && (1 < *pbVar3 - 0x10)) {
          if ((iVar1 == 0) || (pbVar3[6] != *(byte *)(iVar1 + 6))) {
            if ((iVar4 != 0) && (pbVar3[6] == *(byte *)(iVar4 + 6))) {
              *pbVar3 = 0;
            }
          }
          else {
            *pbVar3 = 0;
          }
        }
        iVar2 = iVar2 + 1;
        pbVar3 = pbVar3 + 7;
      } while (iVar2 != 0xb);
    }
  }
  return;
}

