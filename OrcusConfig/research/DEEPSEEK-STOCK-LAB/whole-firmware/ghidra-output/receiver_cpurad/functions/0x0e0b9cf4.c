
undefined4 FUN_0e0b9cf4(int param_1,uint param_2)

{
  undefined4 uVar1;
  uint *puVar2;
  
  if (*(char *)((uint)*(byte *)(param_1 + 4) * 0xc + DAT_0e0b9d10 + 10) == '\0') {
    return DAT_0e0b9d18;
  }
  puVar2 = (uint *)(DAT_0e0b9d14 + (uint)*(byte *)(param_1 + 4) * 4);
  if ((int)((*puVar2 >> (param_2 & 0xff)) << 0x1f) < 0) {
    uVar1 = DAT_0e0b9398;
  }
  else {
    do {
    } while (*puVar2 != *puVar2);
    *puVar2 = 1 << (param_2 & 0xff) | *puVar2;
    uVar1 = DAT_0e0b9394;
  }
  return uVar1;
}

