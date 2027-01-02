
void FUN_0e06c630(void)

{
  uint uVar1;
  uint *puVar2;
  
  puVar2 = DAT_0e06c638;
  uVar1 = DAT_0e06c638[1];
  *(undefined4 *)(*DAT_0e06c638 + 0x308) = 0xffffffff;
  FUN_0e075800((*puVar2 & 0x1fffff) >> 0xc);
  *(undefined1 *)((uint)(byte)uVar1 * 0xc + DAT_0e07a590 + 8) = 0;
  return;
}

