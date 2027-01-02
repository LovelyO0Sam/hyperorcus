
void FUN_0e074d4c(void)

{
  undefined4 *puVar1;
  uint uVar2;
  
  uVar2 = *DAT_0e074d80;
  *DAT_0e074d80 = uVar2 & 0xfffffffe;
  puVar1 = DAT_0e074d84;
  if ((int)(uVar2 << 0x1f) < 0) {
    FUN_0e08150a(*(undefined1 *)*DAT_0e074d84,((undefined1 *)*DAT_0e074d84)[1]);
    FUN_0e074d08(0);
    FUN_0e084e68();
    *puVar1 = 0;
  }
  return;
}

