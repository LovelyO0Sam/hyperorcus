
void FUN_0e06a870(void)

{
  int iVar1;
  int iVar2;
  int extraout_r2;
  uint local_c;
  
  local_c = 0x47;
  iVar1 = FUN_0e069ae0(&local_c);
  *(int *)(iVar1 + 4) = 1 << (local_c & 0xff);
  FUN_0e085400(0x32);
  iVar1 = FUN_0e069b00(*(undefined1 *)(DAT_0e06a8b4 + 0xf),*(undefined1 *)(DAT_0e06a8b4 + 0x10));
  iVar2 = FUN_0e069b00(*(undefined1 *)(extraout_r2 + 0x16),*(undefined1 *)(extraout_r2 + 0x17));
  if ((iVar1 == 0) || (iVar2 == 0)) {
    FUN_0e08033e(DAT_0e06a8b8,1);
  }
  FUN_0e080324();
  return;
}

