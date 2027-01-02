
void FUN_0e0756bc(void)

{
  int iVar1;
  uint uVar2;
  int iVar3;
  
  iVar1 = DAT_0e0756dc;
  uVar2 = *(uint *)(DAT_0e0756dc + 0x90);
  for (iVar3 = 0; iVar3 < (int)((uVar2 & 0xffff) >> 8); iVar3 = iVar3 + 1) {
    *(int *)(iVar1 + 0x98) = iVar3;
    *(undefined4 *)(iVar1 + 0xa0) = 0;
  }
  return;
}

