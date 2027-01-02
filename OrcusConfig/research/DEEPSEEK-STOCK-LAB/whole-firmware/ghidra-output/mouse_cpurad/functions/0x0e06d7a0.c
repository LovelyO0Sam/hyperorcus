
undefined1 * FUN_0e06d7a0(void)

{
  char *pcVar1;
  undefined4 uVar2;
  int iVar3;
  code *pcVar4;
  undefined1 uStack00000000;
  
  pcVar1 = DAT_0e06d808;
  iVar3 = *DAT_0e06d804;
  if (*(int *)(iVar3 + 0x108) != 0) {
    *(undefined4 *)(iVar3 + 0x108) = 0;
    if (*pcVar1 == '\0') {
      FUN_0e07d750(DAT_0e06d81c);
    }
    else {
      *(undefined4 *)(iVar3 + 4) = 1;
      FUN_0e080412(7);
      pcVar4 = *(code **)(*(int *)(DAT_0e06d80c + 4) + 0x47);
      if (pcVar4 != (code *)0x0) {
        (*pcVar4)(*DAT_0e06d810 + 1,*DAT_0e06d814);
      }
      uVar2 = DAT_0e06d818;
      *pcVar1 = '\0';
      FUN_0e08046e(uVar2,1);
    }
  }
  FUN_0e075858();
  FUN_0e075398();
  return &uStack00000000;
}

