
void FUN_0e08048a(void)

{
  uint uVar1;
  uint uVar2;
  
  uVar2 = 0;
  do {
    uVar1 = uVar2 & 0xff;
    uVar2 = uVar2 + 1;
    FUN_0e06e98c(uVar1);
  } while (uVar2 != 6);
  return;
}

