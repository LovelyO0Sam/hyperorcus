
void FUN_0e0b2738(undefined4 param_1,undefined4 param_2)

{
  char cVar1;
  undefined4 uVar2;
  code *pcVar3;
  int iVar4;
  undefined4 extraout_r1;
  undefined8 uVar5;
  
  pcVar3 = DAT_0e0b2770;
  uVar2 = DAT_0e0b276c;
  do {
    do {
      uVar5 = FUN_0e0bb67c(uVar2,param_2,0xffffffff,0xffffffff);
      param_2 = (undefined4)((ulonglong)uVar5 >> 0x20);
      iVar4 = (int)uVar5;
    } while (iVar4 == 0);
    cVar1 = *(char *)(iVar4 + 5);
    if ((cVar1 == '\x05') || (cVar1 == '\a')) {
      (*pcVar3)(cVar1,iVar4 + 6,*(undefined1 *)(iVar4 + 4));
    }
    FUN_0e0c27ea(iVar4);
    param_2 = extraout_r1;
  } while( true );
}

