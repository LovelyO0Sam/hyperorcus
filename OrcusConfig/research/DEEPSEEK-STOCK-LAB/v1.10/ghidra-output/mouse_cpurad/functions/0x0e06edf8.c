
undefined4 FUN_0e06edf8(uint param_1,undefined4 param_2)

{
  int iVar1;
  int iVar2;
  int iVar3;
  undefined4 uVar4;
  
  iVar1 = DAT_0e06ee3c;
  iVar2 = 0;
  uVar4 = 0;
  iVar3 = DAT_0e06ee3c;
  do {
    if (*(ushort *)(iVar2 * 0x44 + iVar1 + 0x19) == param_1) {
      FUN_0e088668(param_2,iVar3 + 0x19,0x44);
      uVar4 = 1;
    }
    iVar2 = iVar2 + 1;
    FUN_0e06e704();
    iVar3 = iVar3 + 0x44;
  } while (iVar2 != 0x14);
  return uVar4;
}

