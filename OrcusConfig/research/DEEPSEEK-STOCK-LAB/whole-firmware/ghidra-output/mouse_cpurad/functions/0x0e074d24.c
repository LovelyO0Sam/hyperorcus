
void FUN_0e074d24(void)

{
  undefined4 *puVar1;
  uint uVar2;
  
  uVar2 = *DAT_0e074d58;
  *DAT_0e074d58 = uVar2 & 0xfffffffe;
  puVar1 = DAT_0e074d5c;
  if ((int)(uVar2 << 0x1f) < 0) {
    FUN_0e08149e(*(undefined1 *)*DAT_0e074d5c,((undefined1 *)*DAT_0e074d5c)[1]);
    FUN_0e074ce0(0);
    FUN_0e084dfc();
    *puVar1 = 0;
  }
  return;
}

