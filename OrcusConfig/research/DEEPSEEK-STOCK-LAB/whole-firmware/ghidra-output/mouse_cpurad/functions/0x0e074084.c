
void FUN_0e074084(undefined4 param_1,undefined4 param_2)

{
  char cVar1;
  byte *pbVar2;
  byte bVar3;
  byte bVar4;
  char *pcVar5;
  
  pbVar2 = DAT_0e074118;
  pcVar5 = (char *)*DAT_0e074110;
  cVar1 = *pcVar5;
  if (cVar1 == '\x03') {
    cVar1 = pcVar5[4];
    *DAT_0e074114 = 1;
    FUN_0e073fa0(pcVar5[1],(int)cVar1,*DAT_0e074118);
    bVar4 = pcVar5[5];
    bVar3 = pcVar5[6];
  }
  else if (cVar1 == '\x04') {
    *DAT_0e074114 = 1;
    FUN_0e073ff4(pcVar5[1],*pbVar2,pcVar5[4],0,param_1);
    bVar4 = pcVar5[4];
    bVar3 = pcVar5[5];
  }
  else {
    if (cVar1 != '\x06') {
      FUN_0e08099c(DAT_0e07411c);
      return;
    }
    cVar1 = pcVar5[4];
    *DAT_0e074114 = 1;
    FUN_0e073e20(pcVar5[1],(int)cVar1,*DAT_0e074118,pcVar5[5],*(undefined4 *)(pcVar5 + 0xc),param_2)
    ;
    bVar4 = pcVar5[6];
    bVar3 = pcVar5[7];
  }
  *DAT_0e074114 = 0;
  if ((byte)(*DAT_0e074118 + 1) <= bVar3) {
    bVar4 = *DAT_0e074118 + 1;
  }
  *DAT_0e074118 = bVar4;
  return;
}

