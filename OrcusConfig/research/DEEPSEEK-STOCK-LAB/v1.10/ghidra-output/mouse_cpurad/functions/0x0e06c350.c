
uint FUN_0e06c350(undefined4 param_1,undefined4 param_2,undefined4 param_3,undefined4 param_4)

{
  byte bVar1;
  uint uVar2;
  byte *pbVar3;
  char cVar4;
  
  FUN_0e080382(DAT_0e06c388,0x7f00,param_3,param_4,param_4);
  uVar2 = 0xffffffff;
  pbVar3 = DAT_0e06c388;
  do {
    bVar1 = *pbVar3;
    pbVar3 = pbVar3 + 1;
    uVar2 = uVar2 ^ bVar1;
    cVar4 = '\b';
    do {
      cVar4 = cVar4 + -1;
      uVar2 = (int)(uVar2 << 0x1f) >> 0x1f & DAT_0e06c38c ^ uVar2 >> 1;
    } while (cVar4 != '\0');
  } while (pbVar3 != DAT_0e06c390);
  return ~uVar2;
}

