
void FUN_0e06c664(void)

{
  uint uVar1;
  uint *puVar2;
  
  puVar2 = DAT_0e06c66c;
  uVar1 = DAT_0e06c66c[1];
  *(undefined4 *)(*DAT_0e06c66c + 0x308) = 0xffffffff;
  FUN_0e075828((*puVar2 & 0x1fffff) >> 0xc);
  *(undefined1 *)((uint)(byte)uVar1 * 0xc + DAT_0e07a5c8 + 8) = 0;
  return;
}

