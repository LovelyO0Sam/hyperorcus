
uint FUN_0e0bd060(byte *param_1,int param_2,ushort *param_3)

{
  uint uVar1;
  byte *pbVar2;
  
  if (param_3 == (ushort *)0x0) {
    uVar1 = 0xffff;
  }
  else {
    uVar1 = (uint)*param_3;
  }
  pbVar2 = param_1 + param_2;
  for (; param_1 != pbVar2; param_1 = param_1 + 1) {
    uVar1 = (uint)*param_1 ^ ((uVar1 & 0xff) << 8 | uVar1 >> 8);
    uVar1 = (uVar1 & 0xff) >> 4 ^ uVar1;
    uVar1 = uVar1 ^ uVar1 << 0xc;
    uVar1 = (uVar1 & 0xff) << 5 ^ uVar1 & 0xffff;
  }
  return uVar1;
}

