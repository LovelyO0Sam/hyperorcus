
void FUN_0e070104(uint param_1,uint param_2)

{
  byte bVar1;
  byte *pbVar2;
  byte *pbVar3;
  undefined4 uVar4;
  int iVar5;
  undefined4 local_1c;
  uint local_18;
  uint local_14;
  
  pbVar3 = DAT_0e070150;
  pbVar2 = DAT_0e07014c;
  bVar1 = *DAT_0e070150;
  if (*DAT_0e07014c == param_1) {
    if (param_2 == bVar1) {
      return;
    }
  }
  else {
    *DAT_0e07014c = (byte)param_1;
    if (param_2 == bVar1) goto LAB_0e07011a;
  }
  *pbVar3 = (byte)param_2;
LAB_0e07011a:
  uVar4 = DAT_0e070154;
  local_18 = (uint)*pbVar2;
  local_14 = (uint)*pbVar3;
  local_1c = 4;
  while (iVar5 = FUN_0e07d418(uVar4,&local_1c,0x3aa,0), iVar5 != 0) {
    FUN_0e06ff68();
  }
  return;
}

