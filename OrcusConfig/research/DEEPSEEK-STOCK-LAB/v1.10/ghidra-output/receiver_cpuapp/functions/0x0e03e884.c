
undefined4 FUN_0e03e884(int param_1,uint param_2)

{
  undefined4 uVar1;
  uint *puVar2;
  
  puVar2 = (uint *)(DAT_0e03e890 + (uint)*(byte *)(param_1 + 4) * 4);
  if ((int)((*puVar2 >> (param_2 & 0xff)) << 0x1f) < 0) {
    uVar1 = DAT_0e03e2f8;
  }
  else {
    do {
    } while (*puVar2 != *puVar2);
    *puVar2 = 1 << (param_2 & 0xff) | *puVar2;
    uVar1 = DAT_0e03e2f4;
  }
  return uVar1;
}

