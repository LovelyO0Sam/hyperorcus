
uint FUN_0e08132c(undefined4 param_1)

{
  uint uVar1;
  uint uVar2;
  
  uVar2 = TT(param_1);
  uVar1 = uVar2 & 0xff;
  if ((uVar2 & 0x10000) == 0) {
    uVar1 = 0xffffffea;
  }
  return uVar1;
}

