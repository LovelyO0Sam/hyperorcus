
int FUN_0e07b9d0(undefined4 param_1,undefined4 param_2,undefined4 param_3,int param_4)

{
  int iVar1;
  byte bVar2;
  int iVar3;
  char cVar4;
  char *extraout_r2;
  char cVar5;
  uint uVar6;
  bool bVar7;
  undefined8 uVar8;
  undefined4 uStack_24;
  
  uStack_24 = param_4;
  uVar8 = FUN_0e07b5e4();
  if ((int)uVar8 != 0) {
    return DAT_0e07ba7c;
  }
  iVar3 = FUN_0e07b5ac(param_1,(int)&uStack_24 + 3);
  if (iVar3 != DAT_0e07ba70) {
    return iVar3;
  }
  bVar2 = uStack_24._3_1_;
  bVar7 = false;
  if (*(short *)(extraout_r2 + 2) == 0) {
    cVar4 = *extraout_r2;
    cVar5 = extraout_r2[1];
    if ((cVar4 != '\0') && (cVar5 == '\0')) {
      if (1 < uStack_24._3_1_) {
        return DAT_0e07ba80;
      }
      bVar7 = true;
    }
  }
  else {
    if ((1 < uStack_24._3_1_) || (param_4 == 0)) {
      return DAT_0e07ba80;
    }
    cVar4 = *extraout_r2;
    cVar5 = extraout_r2[1];
    if (cVar4 != '\0') {
      bVar7 = cVar5 == '\0';
    }
  }
  FUN_0e07b7ac(param_1,(int)((ulonglong)uVar8 >> 0x20),cVar4,cVar5,param_4,param_2,param_3);
  uVar6 = 0;
  if (*(ushort *)(extraout_r2 + 2) != 0) {
    uVar6 = *(ushort *)(extraout_r2 + 2) | 0x1000;
  }
  *(uint *)(DAT_0e07ba74 + 0x5f8) = uVar6;
  iVar1 = DAT_0e07ba78;
  *(byte *)(DAT_0e07ba78 + 100) = bVar2;
  cVar4 = extraout_r2[4];
  *(bool *)(iVar1 + 0x68) = bVar7;
  *(char *)(iVar1 + 0x67) = cVar4;
  *(undefined1 *)(iVar1 + 0x60) = 4;
  return iVar3;
}

