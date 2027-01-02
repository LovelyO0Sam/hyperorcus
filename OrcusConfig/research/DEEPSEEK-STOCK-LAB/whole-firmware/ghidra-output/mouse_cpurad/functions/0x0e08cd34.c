
undefined8 FUN_0e08cd34(int param_1)

{
  byte bVar1;
  undefined1 *puVar2;
  
  bVar1 = *(byte *)(*(byte *)(param_1 + 0x14) + 0xf);
  puVar2 = (undefined1 *)(uint)*(byte *)(*(byte *)(param_1 + 0x14) + 0xf);
  puVar2[2] = 0xa8;
  *puVar2 = 7;
  return CONCAT44((uint)bVar1,1);
}

