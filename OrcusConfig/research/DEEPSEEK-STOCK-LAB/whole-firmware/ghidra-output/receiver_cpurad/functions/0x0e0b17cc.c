
uint FUN_0e0b17cc(int param_1)

{
  byte *pbVar1;
  uint uVar2;
  
  uVar2 = 0xffff;
  pbVar1 = (byte *)(param_1 + -1);
  do {
    pbVar1 = pbVar1 + 1;
    uVar2 = ((uVar2 & 0xff) << 8 | uVar2 >> 8) ^ (uint)*pbVar1;
    uVar2 = uVar2 ^ (uVar2 & 0xff) >> 4;
    uVar2 = uVar2 ^ (uVar2 & 0xf) << 0xc;
    uVar2 = uVar2 ^ (uVar2 & 0xff) << 5;
  } while ((byte *)(param_1 + 3) != pbVar1);
  return uVar2 + (uVar2 >> 8) & 0xff;
}

