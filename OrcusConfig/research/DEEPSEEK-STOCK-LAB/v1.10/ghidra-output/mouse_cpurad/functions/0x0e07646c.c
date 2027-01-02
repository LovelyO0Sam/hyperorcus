
uint FUN_0e07646c(void)

{
  int iVar1;
  uint uVar2;
  
  iVar1 = DAT_0e076490;
  if (*(int *)(DAT_0e076490 + 0x4a4) == 0x10) {
    *(undefined4 *)(DAT_0e076490 + 0x4a4) = 0;
    uVar2 = *(uint *)(iVar1 + 0x4c0);
    *(undefined4 *)(iVar1 + 0x4c0) = 0;
    uVar2 = uVar2 & 1;
  }
  else {
    uVar2 = 0;
  }
  return uVar2;
}

