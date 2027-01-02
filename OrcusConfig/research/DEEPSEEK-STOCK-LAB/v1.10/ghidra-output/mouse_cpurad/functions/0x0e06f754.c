
short FUN_0e06f754(void)

{
  int iVar1;
  int iVar2;
  short sVar3;
  int iVar4;
  
  iVar2 = DAT_0e06f784;
  iVar4 = 0;
  sVar3 = 0;
  do {
    iVar1 = iVar4 * 0x44;
    iVar4 = iVar4 + 1;
    if (*(short *)(iVar1 + iVar2 + 0x19) != -1) {
      sVar3 = sVar3 + 1;
    }
    FUN_0e06e704();
  } while (iVar4 != 0x14);
  return sVar3;
}

