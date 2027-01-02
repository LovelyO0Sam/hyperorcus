
void FUN_0e0b42f8(undefined4 param_1,undefined4 param_2)

{
  char cVar1;
  byte *pbVar2;
  byte bVar3;
  byte bVar4;
  char *pcVar5;
  
  pbVar2 = DAT_0e0b438c;
  pcVar5 = (char *)*DAT_0e0b4384;
  cVar1 = *pcVar5;
  if (cVar1 == '\x03') {
    cVar1 = pcVar5[4];
    *DAT_0e0b4388 = 1;
    FUN_0e0b4214(pcVar5[1],(int)cVar1,*DAT_0e0b438c);
    bVar4 = pcVar5[5];
    bVar3 = pcVar5[6];
  }
  else if (cVar1 == '\x04') {
    *DAT_0e0b4388 = 1;
    FUN_0e0b4268(pcVar5[1],*pbVar2,pcVar5[4],0,param_1);
    bVar4 = pcVar5[4];
    bVar3 = pcVar5[5];
  }
  else {
    if (cVar1 != '\x06') {
      FUN_0e0bd45c(DAT_0e0b4390);
      return;
    }
    cVar1 = pcVar5[4];
    *DAT_0e0b4388 = 1;
    FUN_0e0b4094(pcVar5[1],(int)cVar1,*DAT_0e0b438c,pcVar5[5],*(undefined4 *)(pcVar5 + 0xc),param_2)
    ;
    bVar4 = pcVar5[6];
    bVar3 = pcVar5[7];
  }
  *DAT_0e0b4388 = 0;
  if ((byte)(*DAT_0e0b438c + 1) <= bVar3) {
    bVar4 = *DAT_0e0b438c + 1;
  }
  *DAT_0e0b438c = bVar4;
  return;
}

