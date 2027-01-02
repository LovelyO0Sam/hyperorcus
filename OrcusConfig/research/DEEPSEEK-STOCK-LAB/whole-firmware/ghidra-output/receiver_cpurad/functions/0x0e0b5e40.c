
void FUN_0e0b5e40(int param_1)

{
  int iVar1;
  char cVar2;
  code *pcVar3;
  int iVar4;
  
  iVar1 = DAT_0e0b5e74;
  while( true ) {
    if (param_1 == 0) {
      return;
    }
    iVar4 = *(int *)(param_1 + 4);
    cVar2 = *(char *)(param_1 + 8) + -1;
    *(char *)(param_1 + 8) = cVar2;
    if (cVar2 != '\0') break;
    *(undefined4 *)(param_1 + 0xc) = 0;
    *(undefined4 *)(param_1 + 4) = 0;
    pcVar3 = *(code **)((uint)*(byte *)(param_1 + 10) * 0x24 + iVar1 + 0x18);
    if (pcVar3 == (code *)0x0) {
      FUN_0e0b5cb4();
    }
    else {
      (*pcVar3)();
    }
    param_1 = iVar4;
  }
  return;
}

