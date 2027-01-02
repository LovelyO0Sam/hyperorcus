
undefined4 FUN_0e070ae8(uint param_1,int param_2,uint param_3)

{
  undefined2 uVar1;
  undefined4 uVar2;
  int iVar3;
  int iVar4;
  
  if (param_2 == 0) {
    uVar2 = 0;
  }
  else {
    iVar4 = DAT_0e070b44 + 0xf0;
    iVar3 = DAT_0e070b44;
    do {
      if (*(byte *)(iVar3 + 0x10) == param_1) {
        if (0x37 < param_3) {
          param_3 = 0x38;
        }
        uVar2 = FUN_0e0886b6(iVar3 + 0x18,0,0x38);
        FUN_0e088668(uVar2,param_2,param_3);
        *(char *)(iVar3 + 0x11) = (char)param_3;
        uVar1 = FUN_0e08060a(iVar3 + 0x10,0x10,0);
        *(undefined2 *)(iVar3 + 0x50) = uVar1;
      }
      iVar3 = iVar3 + 0x50;
      FUN_0e06e704();
    } while (iVar3 != iVar4);
    FUN_0e070a24();
    uVar2 = 1;
  }
  return uVar2;
}

