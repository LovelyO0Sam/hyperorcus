
undefined1 * FUN_0e06d7c4(void)

{
  char *pcVar1;
  undefined4 uVar2;
  int iVar3;
  code *pcVar4;
  undefined1 uStack00000000;
  
  pcVar1 = DAT_0e06d82c;
  iVar3 = *DAT_0e06d828;
  if (*(int *)(iVar3 + 0x108) != 0) {
    *(undefined4 *)(iVar3 + 0x108) = 0;
    if (*pcVar1 == '\0') {
      FUN_0e07d788(DAT_0e06d840);
    }
    else {
      *(undefined4 *)(iVar3 + 4) = 1;
      FUN_0e08047e(7);
      pcVar4 = *(code **)(*(int *)(DAT_0e06d830 + 4) + 0x47);
      if (pcVar4 != (code *)0x0) {
        (*pcVar4)(*DAT_0e06d834 + 1,*DAT_0e06d838);
      }
      uVar2 = DAT_0e06d83c;
      *pcVar1 = '\0';
      FUN_0e0804da(uVar2,1);
    }
  }
  FUN_0e075880();
  FUN_0e0753c0();
  return &uStack00000000;
}

