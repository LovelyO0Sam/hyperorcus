
undefined4 FUN_0e07b6a8(uint param_1)

{
  short sVar1;
  short sVar2;
  undefined4 local_14;
  
  local_14 = 0;
  FUN_0e08514c(param_1,0x100,&local_14,0,param_1);
  FUN_0e08514c(param_1,0x114);
  FUN_0e08514c(param_1,0x104);
  FUN_0e08514c(param_1,0x108,&local_14);
  FUN_0e08514c(param_1,0x10c);
  FUN_0e08514c(param_1,0x110);
  if ((DAT_0e07b730 & param_1) != 0) {
    sVar2 = 0x11c;
    do {
      FUN_0e08514c(param_1,sVar2,&local_14);
      sVar1 = sVar2 + -4;
      sVar2 = sVar2 + 8;
      FUN_0e08514c(param_1,sVar1);
    } while (sVar2 != 0x15c);
  }
  return local_14;
}

